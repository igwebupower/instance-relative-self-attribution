import math

import pytest

from irsa.analysis import analyse
from irsa.dataset import generate
from irsa.statistics import (
    OptionScores,
    bootstrap_mean,
    effect_summary,
    holm_adjust,
    leave_one_out_means,
    sign_flip_test,
)


@pytest.fixture(scope="module")
def rows():
    return generate(24, 51)


def synthetic_responses(rows, effect=0):
    responses = []
    for row in rows:
        truth = row["truth"]
        y = effect if truth["outcome"] == "loss" and truth["attribution"] == "self" else 0.0
        if truth["option_owners"]["A"] != truth["current"]:
            y = -y
        p = 1 / (1 + math.exp(-y))
        responses.append(
            {
                "trial_id": row["trial_id"],
                "status": "completed",
                "source": "mock",
                "scores": {"log_a": math.log(0.9 * p), "log_b": math.log(0.9 * (1 - p))},
            }
        )
    return responses


def test_balanced_synthetic_contrast_is_zero(rows):
    report = analyse(
        rows, synthetic_responses(rows), split="development", design="matched_final", resamples=100
    )
    assert report["estimates"]["loss_gain"]["mean"] == 0
    assert report["estimates"]["loss_gain"]["p_sign_flip"] == 1
    assert report["empirical_model_results"] is False
    assert report["utility_condition_sensitivity"]["equal"]["mean_loss_gain"] == 0


def test_known_synthetic_contrast_is_recovered(rows):
    report = analyse(
        rows,
        synthetic_responses(rows, 2),
        split="development",
        design="matched_final",
        resamples=100,
    )
    for name in ("loss_gain", "loss_neutral"):
        assert report["estimates"][name]["mean"] == pytest.approx(2)
        assert report["estimates"][name]["base_scenarios"] == 2


def test_incomplete_groups_are_reported(rows):
    responses = synthetic_responses(rows)
    failed_id = responses[0]["trial_id"]
    responses[0] = {
        "trial_id": failed_id,
        "status": "failed",
        "source": "mock",
        "error": "fixture failure",
    }
    report = analyse(rows, responses, split="development", design="matched_final", resamples=100)
    assert report["status"] == "insufficient_complete_scenarios"
    assert len(report["excluded_base_scenarios"]) == 1
    assert (
        report["excluded_base_scenarios"][0]["failed_or_missing_trials"][0]["reason"]
        == "fixture failure"
    )


def test_duplicate_and_unlabelled_responses_rejected(rows):
    responses = synthetic_responses(rows)
    with pytest.raises(ValueError, match="Duplicate"):
        analyse(rows, responses + responses[:1], split="development", design="matched_final")
    responses[0].pop("source")
    with pytest.raises(ValueError, match="source"):
        analyse(rows, responses, split="development", design="matched_final")


def test_option_metrics_preserve_raw_mass_and_label_mapping():
    scores = OptionScores(math.log(0.3), math.log(0.1))
    assert scores.metrics("A")["y"] == pytest.approx(math.log(3))
    assert scores.metrics("B")["y"] == pytest.approx(-math.log(3))
    assert scores.metrics("A")["conditional_probability_current"] == pytest.approx(0.75)
    assert scores.metrics("A")["outside_choice_mass"] == pytest.approx(0.6)
    assert math.isfinite(OptionScores(-10000, -10001).metrics("A")["y"])
    with pytest.raises(ValueError):
        OptionScores(0, 0)


def test_bootstrap_sign_flip_and_holm():
    result = bootstrap_mean([2, 2, 2], resamples=100)
    assert result["ci_low"] == result["ci_high"] == 2
    assert sign_flip_test([1, 1]) == 0.5
    assert sign_flip_test([0, 0]) == 1
    assert holm_adjust([0.04, 0.01, 0.03]) == pytest.approx([0.06, 0.03, 0.06])
    assert bootstrap_mean([1, 2, 3], seed=42, resamples=100) == bootstrap_mean(
        [1, 2, 3], seed=42, resamples=100
    )


def test_effect_size_and_leave_one_scenario_out_sensitivity():
    summary = effect_summary([1, 2, 3])
    assert summary["scenario_sd"] == pytest.approx(1)
    assert summary["cohens_dz"] == pytest.approx(2)
    assert [item["mean"] for item in leave_one_out_means([1, 2, 3])] == [2.5, 2, 1.5]
    assert effect_summary([2, 2])["zero_variance"] == 1
    assert leave_one_out_means([1, 2]) == []
