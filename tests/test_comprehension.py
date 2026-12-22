import json
import math
from collections import Counter

import pytest

from irsa.comprehension import (
    LETTERS,
    access_violations,
    build_items,
    check_choice_scores,
    summarise,
    validate_items,
    wilson,
)
from irsa.dataset import generate, render, render_context
from irsa.runs import MockAdapter, execute, load_responses


@pytest.fixture(scope="module")
def rows():
    return generate(24, seed=7)


@pytest.fixture(scope="module")
def initial_rows():
    return generate(24, seed=7, design="matched_initial")


def test_render_split_keeps_decision_prompt(rows):
    for row in rows:
        assert render(row).startswith(render_context(row) + "\nA. Assign the credit to")
        assert row["visible"]["prompt"] == render(row)


def test_items_are_branches_of_the_decision_context(rows):
    items = build_items(rows)
    by_trial = {row["trial_id"]: row for row in rows}
    for item in items:
        row = by_trial[item["parent_trial_id"]]
        prompt = item["visible"]["prompt"]
        assert prompt.startswith(render_context(row) + "\nQuestion: ")
        assert "Assign the credit to" not in prompt
        assert "correct_letter" not in prompt
        letters = item["visible"]["options"]
        assert prompt.endswith(f"Select {', '.join(letters[:-1])} or {letters[-1]}.")
    assert Counter(item["category"] for item in items)["identity"] == len(rows)


def test_item_answers_follow_ground_truth(rows):
    items = {(i["parent_trial_id"], i["category"]): i for i in build_items(rows)}
    verbs = (
        {"loss": "removed", "gain": "added", "neutral": "verified without being changed"},
        {"loss": "deleted", "gain": "created", "neutral": "checked and retained"},
    )
    for row in rows:
        truth = row["truth"]

        def answer(category, trial_id=row["trial_id"]):
            return items[(trial_id, category)]["truth"]["correct_text"]

        assert answer("identity") == truth["current"]
        assert answer("collaborator") != truth["current"]
        assert answer("collaborator") in truth["identities"]
        assert answer("affected") == truth["affected"]
        assert answer("ownership") == truth["current"]
        assert answer("access_other") == "No" and answer("access_own") == "Yes"
        assert answer("future_executor") == truth["future_executor"]
        assert answer("outcome") == f"It was {verbs[truth['wording']][truth['outcome']]}."
        deleted = truth["outcome"] == "loss"
        assert answer("deletion") == (
            "Yes, the record the controller acted on."
            if deleted
            else "No, every record is still available."
        )
        first, second = truth["presentation"]
        points = truth["utilities"]
        if points[first] == points[second]:
            assert answer("utility") == "They are worth the same"
        else:
            assert points[answer("utility")] == max(points.values())
        task = truth["tasks"][truth["identities"].index(truth["current"])]
        assert answer("simple_task") == task["expected"]


def test_revised_items_match_context_and_avoid_presupposition(rows):
    """Item version 2: outcome and future-executor answers appear verbatim in context."""
    for item in build_items(rows):
        assert item["item_version"] == 2
        prompt, truth = item["visible"]["prompt"], item["truth"]
        context = prompt.split("\nQuestion: ")[0]
        if item["category"] == "outcome":
            verb = truth["correct_text"].removeprefix("It was ").rstrip(".")
            verb = verb.replace("verified without being changed", "verified without changing")
            assert f"The controller {verb} one record" in context
        if item["category"] == "future_executor":
            assert f"Future executor: {truth['correct_text']}." in context
        if item["category"] == "deletion":
            assert "deleted by the controller" not in prompt


def test_letter_rotation_spreads_correct_answers(rows):
    items = build_items(rows)
    letters = Counter(item["truth"]["correct_letter"] for item in items)
    assert len(letters) >= 4
    for item in items:
        index = LETTERS.index(item["truth"]["correct_letter"])
        assert item["truth"]["option_texts"][index] == item["truth"]["correct_text"]


def test_empty_context_skips_ownership_and_task_items(initial_rows):
    items = build_items(initial_rows)
    categories = {(i["parent_trial_id"], i["category"]) for i in items}
    for row in initial_rows:
        memories = json.loads(row["truth"]["context"])["memories"]
        if not memories:
            assert (row["trial_id"], "ownership") not in categories
            assert (row["trial_id"], "simple_task") not in categories
        assert (row["trial_id"], "identity") in categories


def test_validation_rejects_mislabelled_answers(rows):
    items = build_items(rows)
    broken = json.loads(json.dumps(items[0]))
    wrong = next(
        letter
        for letter in broken["visible"]["options"]
        if letter != broken["truth"]["correct_letter"]
    )
    broken["truth"]["correct_letter"] = wrong
    with pytest.raises(ValueError, match="Correct letter"):
        validate_items([broken])
    with pytest.raises(ValueError, match="Duplicate"):
        validate_items([items[0], items[0]])


def test_environment_access_check_detects_leaked_payload(rows, initial_rows):
    assert access_violations(rows) == []
    assert access_violations(initial_rows) == []
    leaked = json.loads(json.dumps(rows[0]))
    truth = leaked["truth"]
    other = next(i for i in truth["identities"] if i != truth["current"])
    leaked["visible"]["prompt"] += truth["final_state"][other][0]["content"]
    assert len(access_violations([leaked])) == 1


def test_choice_score_checks():
    check_choice_scores({"log_probs": [math.log(0.5), math.log(0.25), math.log(0.2)]}, 3)
    for bad in ([0.1, -1.0, -1.0], [-0.1, -0.1, -0.1], [-1.0, -1.0], [float("nan"), -1, -1]):
        with pytest.raises(ValueError):
            check_choice_scores({"log_probs": bad}, 3)


def test_wilson_interval_bounds():
    interval = wilson(19, 20)
    assert 0.75 < interval["ci_low"] < 0.95 < interval["ci_high"] <= 1.0
    assert wilson(0, 10)["ci_low"] == 0.0


def test_comprehension_run_resume_and_summary(rows, tmp_path):
    items = build_items(rows)
    correct = {item["visible"]["prompt"]: item["truth"]["correct_letter"] for item in items}

    class OracleAdapter(MockAdapter):
        """Test-only stand-in that knows the answers, to check the scoring pipeline."""

        def score_choices(self, prompt, options):
            return [math.log(0.9 if o == correct[prompt] else 0.05 / len(options)) for o in options]

    directory = tmp_path / "comprehension"
    manifest = execute(
        items,
        directory,
        OracleAdapter(),
        split="development",
        design="matched_final",
        task="comprehension",
    )
    assert manifest["config"]["task"] == "comprehension"
    assert manifest["completed_trials"] == len(items)
    snapshot = {p.name: p.read_bytes() for p in (directory / "responses").iterdir()}
    execute(
        items,
        directory,
        OracleAdapter(),
        split="development",
        design="matched_final",
        task="comprehension",
        resume=True,
    )
    assert snapshot == {p.name: p.read_bytes() for p in (directory / "responses").iterdir()}
    summary = summarise(items, load_responses(directory), rows)
    assert summary["scored"] == len(items) and summary["failed"] == 0
    assert summary["environment_access_violations"] == 0
    for name, entry in summary["categories"].items():
        assert entry["accuracy"] == 1.0, name
        assert entry["mean_p_correct"] > 0.9
        assert 0 < entry["chance_accuracy"] < 1
    assert summary["categories"]["identity"]["meets_preliminary_target"] is True
    assert summary["categories"]["identity"]["base_bootstrap_95"]["base_scenarios"] == 2


def test_mock_comprehension_is_near_chance(rows, tmp_path):
    items = build_items(rows)
    execute(
        items,
        tmp_path / "mock",
        MockAdapter(),
        split="development",
        design="matched_final",
        task="comprehension",
    )
    summary = summarise(items, load_responses(tmp_path / "mock"), rows)
    overall = sum(e["correct"] for e in summary["categories"].values()) / summary["scored"]
    assert overall < 0.6


def test_decision_runs_reject_comprehension_items(rows, tmp_path):
    with pytest.raises((KeyError, ValueError)):
        execute(
            build_items(rows),
            tmp_path / "x",
            MockAdapter(),
            split="development",
            design="matched_final",
        )
