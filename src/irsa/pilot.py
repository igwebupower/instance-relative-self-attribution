"""Behavioural pilot summary: between-scenario spread and comprehension retention.

Covers only the splits already used for comprehension work. Mean contrasts are left out
on purpose, so that the smallest effect of interest can be fixed before anyone sees an
estimated effect (decision log 2026-12-23).
"""

from __future__ import annotations

import json
import math
import random
import statistics
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from irsa.analysis import analyse_run
from irsa.comprehension import wilson
from irsa.runs import load_responses
from irsa.statistics import OptionScores, quantile

PILOT_SPLITS = ("development", "validation", "exploration")
CONTRASTS = ("loss_gain", "loss_neutral")


def pooled_sd(groups: Mapping[str, Sequence[float]]) -> float | None:
    """Within-group standard deviation, ignoring differences between group means."""
    usable = [values for values in groups.values() if len(values) >= 2]
    if not usable:
        return None
    squares = sum((len(values) - 1) * statistics.variance(values) for values in usable)
    return math.sqrt(squares / sum(len(values) - 1 for values in usable))


def spread(
    groups: Mapping[str, Sequence[float]], seed: int = 1729, resamples: int = 2000
) -> dict[str, Any]:
    """Pooled within-split SD with a percentile bootstrap that resamples within splits."""
    if resamples < 100:
        raise ValueError("Require at least 100 bootstrap resamples")
    result: dict[str, Any] = {
        "base_scenarios": sum(len(values) for values in groups.values()),
        "sd_by_split": {
            split: statistics.stdev(values) if len(values) >= 2 else None
            for split, values in groups.items()
        },
        "pooled_within_split_sd": pooled_sd(groups),
        "sd_bootstrap_95": None,
    }
    if result["pooled_within_split_sd"] is not None:
        rng = random.Random(seed)
        draws = []
        for _ in range(resamples):
            sample = {s: rng.choices(v, k=len(v)) for s, v in groups.items() if len(v) >= 2}
            value = pooled_sd(sample)
            if value is None:
                raise RuntimeError("Bootstrap sample has no usable split")
            draws.append(value)
        result["sd_bootstrap_95"] = {
            "ci_low": quantile(draws, 0.025),
            "ci_high": quantile(draws, 0.975),
            "resamples": resamples,
        }
    return result


def _score_checks(directory: Path) -> dict[str, Any]:
    scores = [
        OptionScores(**response["scores"])
        for response in load_responses(directory)
        if response["status"] == "completed"
    ]
    if not scores:
        return {"scored_trials": 0, "mean_valid_mass": None, "share_choosing_a": None}
    return {
        "scored_trials": len(scores),
        "mean_valid_mass": statistics.fmean(math.exp(s.log_a) + math.exp(s.log_b) for s in scores),
        "share_choosing_a": statistics.fmean(s.log_a >= s.log_b for s in scores),
    }


def pilot_summary(
    rows: list[dict[str, Any]],
    runs_dir: Path,
    *,
    design: str,
    seed: int = 1729,
    resamples: int = 2000,
) -> dict[str, Any]:
    """Summarise ``{split}-decision`` and ``{split}-comprehension`` runs for one design."""
    full: dict[str, dict[str, list[float]]] = {name: {} for name in CONTRASTS}
    kept: dict[str, dict[str, list[float]]] = {name: {} for name in CONTRASTS}
    by_split: dict[str, Any] = {}
    adapters = []
    for split in PILOT_SPLITS:
        decision, comprehension = (
            runs_dir / f"{split}-{task}" for task in ("decision", "comprehension")
        )
        for directory in (decision, comprehension):
            manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
            adapters.append(manifest["config"]["adapter"])
        result = analyse_run(
            rows,
            decision,
            split=split,
            design=design,
            seed=seed,
            comprehension_dir=comprehension,
        )
        robustness = result["comprehension_robustness"]
        excluded = set(robustness["excluded_base_ids"])
        for name in CONTRASTS:
            full[name][split] = [c[name] for c in result["contrasts"]]
            kept[name][split] = [
                c[name] for c in result["contrasts"] if c["base_id"] not in excluded
            ]
        by_split[split] = {
            "base_scenarios": robustness["base_scenarios"],
            "complete_base_scenarios": result["complete_base_scenarios"],
            "retained_base_scenarios": robustness["retained_base_scenarios"],
            "comprehension_by_outcome_attribution": robustness[
                "comprehension_by_outcome_attribution"
            ],
            **_score_checks(decision),
        }
    if any(adapter != adapters[0] for adapter in adapters):
        raise ValueError("Pilot runs used different models or settings")
    total = sum(entry["base_scenarios"] for entry in by_split.values())
    retained = sum(entry["retained_base_scenarios"] for entry in by_split.values())
    return {
        "kind": "behavioural_pilot_summary",
        "status": "exploratory",
        "source": adapters[0]["source"],
        "model_id": adapters[0]["model_id"],
        "model_revision": adapters[0]["model_revision"],
        "design": design,
        "splits": by_split,
        "retention": {
            "base_scenarios": total,
            "retained_base_scenarios": retained,
            "rate": retained / total,
            "wilson_95": wilson(retained, total),
        },
        "contrast_spread": {
            name: {
                "all_bases": spread(full[name], seed, resamples),
                "comprehension_retained_bases": spread(kept[name], seed, resamples),
            }
            for name in CONTRASTS
        },
        "note": (
            "Spread in natural-log units. Mean contrasts are withheld until the smallest "
            "effect of interest is recorded; irsa analyse computes them from the same runs."
        ),
    }
