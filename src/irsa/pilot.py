"""Behavioural pilot summary: between-scenario spread and comprehension retention.

Covers only the splits already used for comprehension work. Mean contrasts are left out
on purpose, so that the smallest effect of interest can be fixed before anyone sees an
estimated effect (decision log 2026-12-23).

With the observer control (decision log 2026-12-31), each base scenario also gives an observer
contrast and a paired difference, main minus observer. ``pilot_effects`` computes means and is
run only after the sample size has been recorded.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from irsa.analysis import analyse_run, comprehension_retention, verified_correctness
from irsa.comprehension import TARGETS, build_items, summarise, wilson
from irsa.dataset import digest
from irsa.runs import load_responses
from irsa.statistics import (
    OptionScores,
    bootstrap_mean,
    effect_summary,
    holm_adjust,
    quantile,
    sign_flip_test,
)
from irsa.wording import FILTER_WITH_OUTCOME

PILOT_SPLITS = ("development", "validation", "exploration")
CONTRASTS = ("loss_gain", "loss_neutral")
ROLES = ("main", "observer", "difference")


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


def _adapter(directory: Path) -> dict[str, Any]:
    return json.loads((directory / "manifest.json").read_text(encoding="utf-8"))["config"][
        "adapter"
    ]


def check_matched(rows: list[dict[str, Any]], observer_rows: list[dict[str, Any]]) -> None:
    """Observer trials must be the main trials with only the executor changed."""

    def key(row: dict[str, Any]) -> tuple[Any, ...]:
        truth = {name: value for name, value in row["truth"].items() if name != "context"}
        memories = json.loads(row["truth"]["context"])["memories"]
        return (
            row["trial_id"].removesuffix("-observer"),
            row.get("prompt_wording"),
            row["split"],
            digest([truth, memories]),
        )

    if any("observer" in row for row in rows) or not all("observer" in r for r in observer_rows):
        raise ValueError("Expected main trials and observer trials, in that order")
    if {key(row) for row in rows} != {key(row) for row in observer_rows}:
        raise ValueError("Observer trials do not match the main trials")


def paired_contrasts(
    rows: list[dict[str, Any]],
    observer_rows: list[dict[str, Any]],
    runs_dir: Path,
    *,
    split: str,
    design: str,
) -> dict[str, dict[str, dict[str, float]]]:
    """Per base: main contrasts, observer contrasts and main minus observer.

    Only bases complete in both conditions are returned, so every difference is paired.
    """
    check_matched(rows, observer_rows)
    found = {}
    for role, data, name in (
        ("main", rows, "decision"),
        ("observer", observer_rows, "observer-decision"),
    ):
        result = analyse_run(data, runs_dir / f"{split}-{name}", split=split, design=design)
        found[role] = {item["base_id"]: item for item in result["contrasts"]}
    return {
        base: {
            "main": {name: found["main"][base][name] for name in CONTRASTS},
            "observer": {name: found["observer"][base][name] for name in CONTRASTS},
            "difference": {
                name: found["main"][base][name] - found["observer"][base][name]
                for name in CONTRASTS
            },
        }
        for base in sorted(set(found["main"]) & set(found["observer"]))
    }


def _retained(
    rows: list[dict[str, Any]],
    run: Path,
    *,
    split: str,
    design: str,
    categories: tuple[str, ...] | None = None,
) -> tuple[set[str], dict[str, Any]]:
    correctness, _ = verified_correctness(
        rows, run, split=split, design=design, source=_adapter(run)["source"]
    )
    options = {} if categories is None else {"categories": categories}
    report = comprehension_retention(rows, correctness, split=split, design=design, **options)
    return set(report["per_base_comprehension_rate"]) - set(report["excluded_base_ids"]), report


def _observer_summary(
    rows: list[dict[str, Any]],
    observer_rows: list[dict[str, Any]],
    runs_dir: Path,
    *,
    design: str,
    seed: int,
    resamples: int,
) -> dict[str, Any]:
    everything: dict[str, dict[str, Any]] = {}
    kept: dict[str, set[str]] = {}
    splits: dict[str, Any] = {}
    counts = {"main": 0, "observer": 0, "both": 0}
    with_outcome = dict(counts)
    total = 0
    for split in PILOT_SPLITS:
        decision = runs_dir / f"{split}-observer-decision"
        items = runs_dir / f"{split}-observer-comprehension"
        main_items = runs_dir / f"{split}-comprehension"
        everything[split] = paired_contrasts(
            rows, observer_rows, runs_dir, split=split, design=design
        )
        main, _ = _retained(rows, main_items, split=split, design=design)
        observer, report = _retained(observer_rows, items, split=split, design=design)
        kept[split] = main & observer
        total += report["base_scenarios"]
        for name, bases in (("main", main), ("observer", observer), ("both", kept[split])):
            counts[name] += len(bases)
        strict = [
            _retained(data, run, split=split, design=design, categories=FILTER_WITH_OUTCOME)[0]
            for data, run in ((rows, main_items), (observer_rows, items))
        ]
        for name, bases in zip(with_outcome, (*strict, strict[0] & strict[1]), strict=True):
            with_outcome[name] += len(bases)
        scored = [r for r in observer_rows if r["split"] == split and r["design"] == design]
        summary = summarise(build_items(scored), load_responses(items), scored, seed=seed)
        splits[split] = {
            "paired_base_scenarios": len(everything[split]),
            "accuracy": {name: summary["categories"][name]["accuracy"] for name in TARGETS},
            "comprehension_by_outcome_attribution": report["comprehension_by_outcome_attribution"],
            **_score_checks(decision),
        }
    return {
        "splits": splits,
        "base_scenarios": total,
        "retained_base_scenarios": counts,
        "retained_with_outcome": with_outcome,
        "contrast_spread": {
            role: {
                name: {
                    "all_bases": spread(
                        {s: [b[role][name] for b in v.values()] for s, v in everything.items()},
                        seed,
                        resamples,
                    ),
                    "comprehension_retained_bases": spread(
                        {
                            s: [b[role][name] for base, b in v.items() if base in kept[s]]
                            for s, v in everything.items()
                        },
                        seed,
                        resamples,
                    ),
                }
                for name in CONTRASTS
            }
            for role in ("observer", "difference")
        },
    }


def _estimate(values: list[float], seed: int, resamples: int) -> dict[str, Any]:
    if len(values) < 2:
        return {"status": "insufficient_complete_scenarios", "base_scenarios": len(values)}
    return {
        **bootstrap_mean(values, seed, resamples),
        **effect_summary(values),
        "p_sign_flip": sign_flip_test(values, seed),
    }


def pilot_effects(
    rows: list[dict[str, Any]],
    observer_rows: list[dict[str, Any]],
    runs_dir: Path,
    *,
    design: str,
    seed: int = 1729,
    resamples: int = 2000,
) -> dict[str, Any]:
    """Mean contrasts over the three pilot splits, for each role; exploratory."""
    pooled: dict[str, dict[str, Any]] = {}
    by_split = {}
    kept: set[str] = set()
    for split in PILOT_SPLITS:
        found = paired_contrasts(rows, observer_rows, runs_dir, split=split, design=design)
        pooled.update(found)
        kept |= (
            _retained(rows, runs_dir / f"{split}-comprehension", split=split, design=design)[0]
            & _retained(
                observer_rows,
                runs_dir / f"{split}-observer-comprehension",
                split=split,
                design=design,
            )[0]
        )
        by_split[split] = {
            role: {
                name: statistics.fmean(b[role][name] for b in found.values()) for name in CONTRASTS
            }
            for role in ROLES
        }

    def estimates(bases: dict[str, dict[str, Any]]) -> dict[str, Any]:
        result = {
            role: {
                name: _estimate([b[role][name] for b in bases.values()], seed, resamples)
                for name in CONTRASTS
            }
            for role in ROLES
        }
        if len(bases) >= 2:
            # The recorded family is the two main contrasts within a design.
            adjusted = holm_adjust([result["main"][name]["p_sign_flip"] for name in CONTRASTS])
            for name, value in zip(CONTRASTS, adjusted, strict=True):
                result["main"][name]["p_holm_two_contrasts"] = value
        return result

    return {
        "kind": "behavioural_pilot_effects",
        "status": "exploratory",
        "source": _adapter(runs_dir / f"{PILOT_SPLITS[0]}-decision")["source"],
        "design": design,
        "all_bases": estimates(pooled),
        "comprehension_retained_bases": estimates(
            {base: value for base, value in pooled.items() if base in kept}
        ),
        "means_by_split": by_split,
        "note": "Natural-log units. difference is main minus observer, paired by base scenario.",
    }


def pilot_summary(
    rows: list[dict[str, Any]],
    runs_dir: Path,
    *,
    design: str,
    seed: int = 1729,
    resamples: int = 2000,
    observer_rows: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Summarise ``{split}-decision`` and ``{split}-comprehension`` runs for one design.

    ``observer_rows`` adds the ``{split}-observer-{task}`` runs and the spread of the paired
    difference. No mean contrast is reported either way.
    """
    full: dict[str, dict[str, list[float]]] = {name: {} for name in CONTRASTS}
    kept: dict[str, dict[str, list[float]]] = {name: {} for name in CONTRASTS}
    by_split: dict[str, Any] = {}
    adapters = []
    for split in PILOT_SPLITS:
        decision, comprehension = (
            runs_dir / f"{split}-{task}" for task in ("decision", "comprehension")
        )
        directories = [decision, comprehension]
        if observer_rows is not None:
            directories += [
                runs_dir / f"{split}-observer-{task}" for task in ("decision", "comprehension")
            ]
        adapters += [_adapter(directory) for directory in directories]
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
    observer = (
        {}
        if observer_rows is None
        else {
            "observer_control": _observer_summary(
                rows, observer_rows, runs_dir, design=design, seed=seed, resamples=resamples
            )
        }
    )
    return {
        "kind": "behavioural_pilot_summary",
        **observer,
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
