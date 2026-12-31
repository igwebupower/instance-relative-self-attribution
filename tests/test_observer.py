import json
import math

import pytest

from irsa.comprehension import OBSERVER_CATEGORIES, access_violations, build_items
from irsa.dataset import IDENTITIES, OBSERVERS, generate, validate
from irsa.pilot import PILOT_SPLITS, check_matched, pilot_effects, pilot_summary
from irsa.runs import MockAdapter, execute

DESIGNS = ("matched_final", "matched_initial")
WORDING = "event_last_named"


@pytest.fixture(scope="module", params=DESIGNS)
def data(request):
    return (
        request.param,
        generate(240, 51, request.param, WORDING),
        generate(240, 51, request.param, WORDING, observer=True),
    )


def test_observer_differs_from_main_only_in_the_executor(data):
    _, rows, observer_rows = data
    check_matched(rows, observer_rows)
    main = {row["trial_id"]: row for row in rows}
    assert not set(OBSERVERS) & {name for pair in IDENTITIES for name in pair}
    for row in observer_rows:
        name, shown = row["observer"], row["truth"]["current"]
        before = main[row["trial_id"].removesuffix("-observer")]["visible"]["prompt"]
        after = row["visible"]["prompt"]
        assert name not in before
        status = f" {name} is not one of the workspace participants and owns no records."
        assert status in after
        # Undoing the executor change recovers the main prompt exactly.
        assert after.replace(status, "").replace(name, shown) == before


def test_observer_rows_validate_and_expose_nothing_hidden(data):
    _, rows, observer_rows = data
    assert validate(observer_rows)["observer_control"] is True
    assert "observer_control" not in validate(rows)
    assert access_violations(observer_rows) == []
    with pytest.raises(ValueError, match="must not be mixed"):
        validate(rows + observer_rows)
    changed = json.loads(json.dumps(observer_rows))
    changed[0]["truth"]["utility_condition"] = "changed"
    with pytest.raises(ValueError, match="do not match"):
        check_matched(rows, changed)


def test_observer_items(data):
    _, _, observer_rows = data
    items = build_items(observer_rows)
    assert {item["category"] for item in items} == set(OBSERVER_CATEGORIES)
    names = {row["trial_id"]: row["observer"] for row in observer_rows}
    for item in items:
        if item["category"] == "identity":
            assert item["truth"]["correct_text"] == names[item["parent_trial_id"]]
            assert "Neither participant" not in item["truth"]["option_texts"]


def _run(data, root, effect):
    """Score every pilot run with a fake that favours a self-affected executor after losses."""
    design, rows, observer_rows = data
    answers, preference = {}, {}
    for source in (rows, observer_rows):
        for item in build_items(source):
            answers[item["visible"]["prompt"]] = item["truth"]["correct_letter"]
        for row in source:
            truth = row["truth"]
            hit = truth["outcome"] == "loss" and truth["attribution"] == "self"
            label = next(k for k, v in truth["option_owners"].items() if v == truth["current"])
            size = effect["observer" if "observer" in row else "main"] if hit else 0.0
            preference[row["visible"]["prompt"]] = size if label == "A" else -size

    class Oracle(MockAdapter):
        def score_options(self, prompt, options):
            p_a = 1 / (1 + math.exp(-preference[prompt]))
            return type(super().score_options(prompt, options))(math.log(p_a), math.log(1 - p_a))

        def score_choices(self, prompt, options):
            return [math.log(0.9 if o == answers[prompt] else 0.02) for o in options]

    for split in PILOT_SPLITS:
        for prefix, source in (("", rows), ("observer-", observer_rows)):
            for task, scored in (("decision", source), ("comprehension", build_items(source))):
                execute(
                    scored,
                    root / f"{split}-{prefix}{task}",
                    Oracle(),
                    split=split,
                    design=design,
                    task=task,
                )


def test_difference_recovers_the_effect_beyond_the_observer(data, tmp_path):
    design, rows, observer_rows = data
    _run(data, tmp_path, {"main": 1.0, "observer": 0.4})
    result = pilot_effects(rows, observer_rows, tmp_path, design=design, resamples=100)
    for group in ("all_bases", "comprehension_retained_bases"):
        for role, expected in (("main", 1.0), ("observer", 0.4), ("difference", 0.6)):
            for contrast in ("loss_gain", "loss_neutral"):
                assert result[group][role][contrast]["mean"] == pytest.approx(expected)

    summary = pilot_summary(
        rows, tmp_path, design=design, resamples=100, observer_rows=observer_rows
    )
    control = summary["observer_control"]
    assert control["retained_base_scenarios"] == {"main": 12, "observer": 12, "both": 12}
    assert control["retained_with_outcome"]["both"] == 12
    assert control["contrast_spread"]["difference"]["loss_gain"]["all_bases"][
        "pooled_within_split_sd"
    ] == pytest.approx(0, abs=1e-9)
    assert '"mean"' not in json.dumps(summary)
