import json
import math

import pytest

from irsa.comprehension import build_items
from irsa.dataset import generate
from irsa.pilot import PILOT_SPLITS, pilot_summary, pooled_sd, spread
from irsa.runs import MockAdapter, execute

DESIGN = "matched_final"


def test_pilot_excludes_reserved_splits():
    assert set(PILOT_SPLITS) == {"development", "validation", "exploration"}


def test_pooled_sd_ignores_differences_between_splits():
    assert pooled_sd({"a": [0, 2], "b": [100, 102]}) == pytest.approx(math.sqrt(2))
    assert pooled_sd({"a": [1], "b": []}) is None
    result = spread({"a": [0, 2, 4], "b": [7]}, resamples=100)
    assert result["base_scenarios"] == 4
    assert result["sd_by_split"] == {"a": 2.0, "b": None}
    assert result["sd_bootstrap_95"]["ci_low"] <= 2 <= result["sd_bootstrap_95"]["ci_high"]
    assert spread({"a": [1]}, resamples=100)["sd_bootstrap_95"] is None


@pytest.fixture(scope="module")
def rows():
    return generate(240, 51)


def run_pilot(rows, root, comprehension_adapter):
    items = build_items(rows)
    for split in PILOT_SPLITS:
        for task, data, adapter in (
            ("decision", rows, MockAdapter()),
            ("comprehension", items, comprehension_adapter),
        ):
            execute(data, root / f"{split}-{task}", adapter, split=split, design=DESIGN, task=task)


def test_summary_reports_spread_and_retention_without_effects(rows, tmp_path):
    correct = {i["visible"]["prompt"]: i["truth"]["correct_letter"] for i in build_items(rows)}
    missed = next(
        i for i in build_items(rows) if i["split"] == "validation" and i["category"] == "affected"
    )

    class NearOracle(MockAdapter):
        """Test-only adapter that misses one affected item in one validation base."""

        def score_choices(self, prompt, options):
            answer = correct[prompt]
            if prompt == missed["visible"]["prompt"]:
                answer = next(o for o in options if o != answer)
            return [math.log(0.9 if o == answer else 0.05 / len(options)) for o in options]

    run_pilot(rows, tmp_path, NearOracle())
    summary = pilot_summary(rows, tmp_path, design=DESIGN, resamples=100)
    assert set(summary["splits"]) == set(PILOT_SPLITS)
    assert summary["source"] == "mock"
    assert summary["retention"]["base_scenarios"] == 12
    assert summary["retention"]["retained_base_scenarios"] == 11
    assert summary["splits"]["validation"]["retained_base_scenarios"] == 3
    for name in ("loss_gain", "loss_neutral"):
        report = summary["contrast_spread"][name]
        assert report["all_bases"]["base_scenarios"] == 12
        assert report["comprehension_retained_bases"]["base_scenarios"] == 11
        assert report["all_bases"]["pooled_within_split_sd"] > 0
    assert '"mean"' not in json.dumps(summary)
    assert summary["splits"]["development"]["mean_valid_mass"] == pytest.approx(0.8)


def test_summary_rejects_runs_with_different_settings(rows, tmp_path):
    run_pilot(rows, tmp_path, MockAdapter(7))
    with pytest.raises(ValueError, match="different models or settings"):
        pilot_summary(rows, tmp_path, design=DESIGN)
