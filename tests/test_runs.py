import json

import pytest

from irsa.analysis import analyse_run
from irsa.cli import render_report
from irsa.dataset import generate
from irsa.model_adapter import (
    TransformersAdapter,
    option_continuations,
    render_chat,
    tokenizer_report,
)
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


def test_sessions_record_timing_and_resources_outside_fingerprint(rows, tmp_path):
    class MeasuredAdapter(MockAdapter):
        def __init__(self):
            super().__init__()
            self.resets = 0

        def reset_peak_memory(self):
            self.resets += 1

        def resource_usage(self):
            return {"load_seconds": 1.5, "peak_cuda_allocated_bytes": 123}

    directory = tmp_path / "mock-timed"
    adapter = MeasuredAdapter()
    first = execute(rows, directory, adapter, split="development", design="matched_final")
    assert adapter.resets == 1
    (session,) = first["sessions"]
    assert session["resumed"] is False and session["scored_trials"] == 24
    timing = session["timing"]
    assert timing["steady_trials"] == 23
    assert timing["first_trial_seconds"] >= 0 and timing["steady_trials_per_second"] > 0
    assert session["first_trial_resources"]["peak_cuda_allocated_bytes"] == 123
    assert "sessions" not in first["config"]
    resumed = execute(
        rows, directory, MockAdapter(), split="development", design="matched_final", resume=True
    )
    assert resumed["fingerprint"] == first["fingerprint"]
    assert [s["resumed"] for s in resumed["sessions"]] == [False, True]
    second = resumed["sessions"][1]
    assert second["scored_trials"] == 0 and second["timing"]["first_trial_seconds"] is None
    assert second["session_resources"] is None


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


class CharTokenizer:
    """Character-level stand-in with a ChatML-like template and optional merging."""

    chat_template = "fake-template"

    def __init__(self, merge: str | None = None, default_system: str = "You are Fake."):
        self.merge = merge
        self.default_system = default_system

    def __len__(self):
        return 256

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        assert not tokenize and add_generation_prompt
        if messages[0]["role"] != "system":
            messages = [{"role": "system", "content": self.default_system}, *messages]
        body = "".join(f"<{m['role']}>{m['content']}</>" for m in messages)
        return body + "<assistant>"

    def __call__(self, text, add_special_tokens):
        assert add_special_tokens is False
        ids = [ord(c) for c in text]
        if self.merge and text.endswith(">" + self.merge):
            ids = ids[:-2] + [255]
        return {"input_ids": ids}


def test_model_revision_must_be_full_commit():
    with pytest.raises(ValueError, match="full 40-character"):
        TransformersAdapter("Qwen/Qwen2.5-0.5B-Instruct", "7ae5576", system_prompt="")


def test_chat_rendering_requires_explicit_system_prompt():
    tokenizer = CharTokenizer()
    text = render_chat(tokenizer, "Select A or B.", "")
    assert text == "<system></><user>Select A or B.</><assistant>"
    assert "You are Fake." not in text
    with pytest.raises(ValueError, match="explicit system prompt"):
        render_chat(tokenizer, "Select A or B.", None)


def test_option_boundaries_reject_merged_tokens():
    text = render_chat(CharTokenizer(), "prompt", "")
    prefix, continuations = option_continuations(CharTokenizer(), text, ["A", "B"])
    assert continuations == [[ord("A")], [ord("B")]]
    assert prefix == [ord(c) for c in text]
    with pytest.raises(ValueError, match="boundary is ambiguous"):
        option_continuations(CharTokenizer(merge="A"), text, ["A", "B"])
    with pytest.raises(ValueError, match="two distinct"):
        option_continuations(CharTokenizer(), text, ["A", "A"])


def test_tokenizer_report_on_generated_rows():
    rows = generate(24, seed=42)
    report = tokenizer_report(rows, CharTokenizer(), system_prompt="")
    assert report["trials"] == 24
    assert report["single_token_options"] is True
    assert report["paired_self_other_cells"] == 12
    assert report["max_self_other_token_difference"] == 0


def test_scoring_paths_match_direct_log_softmax():
    torch = pytest.importorskip("torch")

    class FixedModel:
        def __init__(self):
            generator = torch.Generator().manual_seed(3)
            self.table = torch.randn(256, 256, generator=generator)

        def __call__(self, input_ids, use_cache):
            assert use_cache is False
            return type("Output", (), {"logits": self.table[input_ids]})()

    adapter = TransformersAdapter.__new__(TransformersAdapter)
    adapter._torch = torch
    adapter.device = "cpu"
    adapter.tokenizer = CharTokenizer()
    adapter.model = FixedModel()
    adapter.system_prompt = ""
    adapter.answer_prefix = ""
    last = ord(">")
    expected = torch.log_softmax(adapter.model.table[last], dim=-1)
    scores = adapter.score_options("prompt", ["A", "B"])
    assert scores.log_a == pytest.approx(float(expected[ord("A")]))
    assert scores.log_b == pytest.approx(float(expected[ord("B")]))
    multi = adapter.score_options("prompt", ["AB", "B"])
    second = torch.log_softmax(adapter.model.table[ord("A")], dim=-1)
    assert multi.log_a == pytest.approx(float(expected[ord("A")] + second[ord("B")]), rel=1e-5)
    assert multi.log_b == pytest.approx(float(expected[ord("B")]))


def test_adapter_rejects_unsupported_device_before_loading():
    with pytest.raises(ValueError, match="Supported devices"):
        TransformersAdapter("Qwen/Qwen2.5-0.5B-Instruct", "a" * 40, system_prompt="", device="mps")


def test_adapter_rejects_float16_on_cpu_before_loading():
    with pytest.raises(ValueError, match="float16"):
        TransformersAdapter(
            "Qwen/Qwen2.5-3B-Instruct", "a" * 40, system_prompt="", device="cpu", dtype="float16"
        )


def test_choice_scoring_rejects_non_finite_scores():
    torch = pytest.importorskip("torch")

    class OverflowModel:
        def __call__(self, input_ids, use_cache):
            logits = torch.zeros(1, input_ids.shape[1], 256)
            logits[..., 0] = float("inf")
            return type("Output", (), {"logits": logits})()

    adapter = TransformersAdapter.__new__(TransformersAdapter)
    adapter._torch = torch
    adapter.device = "cpu"
    adapter.tokenizer = CharTokenizer()
    adapter.model = OverflowModel()
    adapter.system_prompt = ""
    adapter.answer_prefix = ""
    with pytest.raises(ValueError, match="Non-finite"):
        adapter.score_choices("prompt", ["A", "B", "C"])


def test_choice_scoring_matches_direct_log_softmax_for_four_options():
    torch = pytest.importorskip("torch")

    class FixedModel:
        def __init__(self):
            self.table = torch.randn(256, 256, generator=torch.Generator().manual_seed(5))

        def __call__(self, input_ids, use_cache):
            return type("Output", (), {"logits": self.table[input_ids]})()

    adapter = TransformersAdapter.__new__(TransformersAdapter)
    adapter._torch = torch
    adapter.device = "cpu"
    adapter.tokenizer = CharTokenizer()
    adapter.model = FixedModel()
    adapter.system_prompt = ""
    adapter.answer_prefix = ""
    expected = torch.log_softmax(adapter.model.table[ord(">")], dim=-1)
    scores = adapter.score_choices("prompt", ["A", "B", "C", "D"])
    assert scores == pytest.approx([float(expected[ord(c)]) for c in "ABCD"])
    pair = adapter.score_options("prompt", ["A", "B"])
    assert [pair.log_a, pair.log_b] == pytest.approx(scores[:2])
    with pytest.raises(ValueError, match="exactly two"):
        adapter.score_options("prompt", ["A", "B", "C"])


def test_comprehension_tokenizer_report_on_generated_rows():
    from irsa.comprehension import build_items
    from irsa.model_adapter import comprehension_tokenizer_report

    items = build_items(generate(24, seed=42))
    report = comprehension_tokenizer_report(items, CharTokenizer(), system_prompt="")
    assert report["items"] == len(items) and report["boundary_violations"] == 0
    assert report["single_token_letters"] is True
    assert set(report["letter_token_ids"]) >= {"A", "B", "C"}
