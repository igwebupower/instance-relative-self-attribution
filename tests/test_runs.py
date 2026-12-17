import json

import pytest

from irsa.analysis import analyse_run
from irsa.cli import render_report
from irsa.dataset import generate
from irsa.model_adapter import TransformersAdapter
from irsa.runs import MockAdapter, execute, load_responses


@pytest.fixture(scope="module")
def rows():
    return generate(24, seed=7)


def test_mock_execution_resume_and_duplicate_prevention(rows, tmp_path):
    directory = tmp_path / "mock-run"
    first = execute(rows, directory, MockAdapter(42), split="development", design="matched_final")
    assert first["source"] == "mock"
    assert first["empirical_model_results"] is False
    assert first["completed_trials"] == 24
    snapshot = {path.name: path.read_bytes() for path in (directory / "responses").iterdir()}
    execute(
        rows, directory, MockAdapter(42), split="development", design="matched_final", resume=True
    )
    assert snapshot == {
        path.name: path.read_bytes() for path in (directory / "responses").iterdir()
    }
    assert len(load_responses(directory)) == 24
    with pytest.raises(FileExistsError):
        execute(rows, directory, MockAdapter(42), split="development", design="matched_final")


def test_resume_rejects_changed_configuration(rows, tmp_path):
    directory = tmp_path / "mock-run"
    execute(rows, directory, MockAdapter(42), split="development", design="matched_final")
    manifest = (directory / "manifest.json").read_bytes()
    with pytest.raises(ValueError, match="differs"):
        execute(
            rows,
            directory,
            MockAdapter(43),
            split="development",
            design="matched_final",
            resume=True,
        )
    assert (directory / "manifest.json").read_bytes() == manifest
    assert not (directory / ".lock").exists()


def test_failures_are_preserved_and_retries_keep_history(rows, tmp_path):
    class FailingAdapter(MockAdapter):
        def score_options(self, prompt, options):
            raise RuntimeError("deliberate fixture failure")

    directory = tmp_path / "mock-failure"
    manifest = execute(
        rows, directory, FailingAdapter(), split="development", design="matched_final"
    )
    assert manifest["failed_trials"] == 24
    assert manifest["status"] == "completed_with_failures"
    manifest = execute(
        rows,
        directory,
        MockAdapter(),
        split="development",
        design="matched_final",
        resume=True,
        retry_failed=True,
    )
    assert manifest["completed_trials"] == 24
    records = load_responses(directory)
    assert all(record["previous_attempts"][0]["error_type"] == "RuntimeError" for record in records)
    assert json.loads((directory / "manifest.json").read_text())["source"] == "mock"


def test_analysis_and_report_verify_provenance(rows, tmp_path):
    from irsa.runs import write_json

    directory = tmp_path / "mock-report"
    execute(rows, directory, MockAdapter(), split="development", design="matched_final")
    metrics = analyse_run(
        rows, directory, split="development", design="matched_final", resamples=100
    )
    write_json(directory / "metrics.json", metrics)
    render_report(directory)
    assert "No empirical model findings" in (directory / "report.md").read_text()
    with pytest.raises(ValueError, match="does not match"):
        analyse_run(rows, directory, split="held_out", design="matched_final", resamples=100)
    response_path = next((directory / "responses").glob("*.json"))
    response = json.loads(response_path.read_text())
    response["status"] = "failed"
    response["error"] = "changed fixture"
    write_json(response_path, response)
    with pytest.raises(ValueError, match="Responses changed"):
        render_report(directory)


def test_partial_run_recovers_without_repeating_saved_trials(rows, tmp_path):
    class InterruptingAdapter(MockAdapter):
        def __init__(self):
            super().__init__()
            self.calls = 0

        def score_options(self, prompt, options):
            self.calls += 1
            if self.calls == 4:
                raise KeyboardInterrupt
            return super().score_options(prompt, options)

    directory = tmp_path / "mock-interrupted"
    with pytest.raises(KeyboardInterrupt):
        execute(rows, directory, InterruptingAdapter(), split="development", design="matched_final")
    assert len(load_responses(directory)) == 3
    assert not (directory / ".lock").exists()
    manifest = execute(
        rows, directory, MockAdapter(), split="development", design="matched_final", resume=True
    )
    assert manifest["completed_trials"] == 24


def test_resume_rejects_altered_manifest_without_rewriting_it(rows, tmp_path):
    directory = tmp_path / "altered-manifest"
    execute(rows, directory, MockAdapter(), split="development", design="matched_final")
    path = directory / "manifest.json"
    manifest = json.loads(path.read_text())
    manifest["config"]["seed"] += 1
    path.write_text(json.dumps(manifest))
    snapshot = path.read_bytes()
    with pytest.raises(ValueError, match="differs"):
        execute(
            rows, directory, MockAdapter(), split="development", design="matched_final", resume=True
        )
    assert path.read_bytes() == snapshot


def test_retry_requires_resume_before_creating_output(rows, tmp_path):
    directory = tmp_path / "invalid-retry"
    with pytest.raises(ValueError, match="requires resume"):
        execute(
            rows,
            directory,
            MockAdapter(),
            split="development",
            design="matched_final",
            retry_failed=True,
        )
    assert not directory.exists()


def test_analysis_rejects_response_outside_run_partition(tmp_path):
    from irsa.dataset import digest
    from irsa.runs import write_json

    rows = generate(120, seed=7)
    directory = tmp_path / "foreign-response"
    manifest = execute(rows, directory, MockAdapter(), split="development", design="matched_final")
    foreign_id = next(row["trial_id"] for row in rows if row["split"] == "held_out")
    record = load_responses(directory)[0]
    record["trial_id"] = foreign_id
    write_json(directory / "responses" / f"{digest(foreign_id)}.json", record)
    assert record["fingerprint"] == manifest["fingerprint"]
    with pytest.raises(ValueError, match="provenance"):
        analyse_run(rows, directory, split="development", design="matched_final", resamples=100)


def test_transformers_adapter_requires_full_revision_and_unambiguous_boundary():
    with pytest.raises(ValueError, match="full 40-character"):
        TransformersAdapter("Qwen/Qwen2.5-0.5B-Instruct", "7ae5576")

    class PrefixTokenizer:
        def __init__(self, ambiguous=False):
            self.ambiguous = ambiguous

        def __call__(self, text, add_special_tokens):
            if text == "prompt":
                ids = [1, 2]
            elif self.ambiguous:
                ids = [1, 9, 3]
            else:
                ids = [1, 2, 3]
            return {"input_ids": ids}

    adapter = TransformersAdapter.__new__(TransformersAdapter)
    adapter.tokenizer = PrefixTokenizer()
    assert adapter._continuation_ids("prompt", "A") == ([1, 2, 3], 2)
    adapter.tokenizer = PrefixTokenizer(ambiguous=True)
    with pytest.raises(ValueError, match="boundary is ambiguous"):
        adapter._continuation_ids("prompt", "A")
