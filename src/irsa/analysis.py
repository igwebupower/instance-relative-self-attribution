"""Paired factorial analysis of recorded model scores, preserving failed trials."""

from __future__ import annotations

import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

from irsa.dataset import digest, validate
from irsa.runs import load_responses
from irsa.statistics import (
    OptionScores,
    bootstrap_mean,
    effect_summary,
    holm_adjust,
    leave_one_out_means,
    sign_flip_test,
)


def analyse(
    rows: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    *,
    split: str,
    design: str,
    seed: int = 1729,
    resamples: int = 2000,
    bases: set[str] | None = None,
) -> dict[str, Any]:
    """Primary paired contrasts; ``bases`` optionally restricts to listed base scenarios."""
    validate(rows)
    if len({r["trial_id"] for r in responses}) != len(responses):
        raise ValueError("Duplicate response records")
    known_ids = {row["trial_id"] for row in rows}
    if any(response["trial_id"] not in known_ids for response in responses):
        raise ValueError("Responses contain unknown trials")
    sources = {response.get("source") for response in responses}
    if not sources or len(sources) != 1 or not sources <= {"mock", "model"}:
        raise ValueError("Responses must identify one consistent source, mock or model")
    selected = [row for row in rows if row["split"] == split and row["design"] == design]
    if not selected:
        raise ValueError("No trials in the requested partition and design")
    if bases is not None:
        selected = [row for row in selected if row["base_id"] in bases]
    response_map = {r["trial_id"]: r for r in responses}
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in selected:
        groups[row["base_id"]].append(row)
    contrasts = []
    utility_contrasts: dict[str, list[float]] = defaultdict(list)
    excluded = []
    for base_id, group in sorted(groups.items()):
        failures = []
        scores: dict[tuple[str, str, str], float] = {}
        for row in group:
            response = response_map.get(row["trial_id"])
            if response is None or response.get("status") != "completed":
                failures.append(
                    {
                        "trial_id": row["trial_id"],
                        "reason": "missing"
                        if response is None
                        else response.get("error", "failed"),
                    }
                )
                continue
            truth = row["truth"]
            option_scores = OptionScores(**response["scores"])
            label = next(
                label
                for label, owner in truth["option_owners"].items()
                if owner == truth["current"]
            )
            value = float(option_scores.metrics(label)["y"])
            scores[(truth["current"], truth["attribution"], truth["outcome"])] = value
        if failures:
            excluded.append({"base_id": base_id, "failed_or_missing_trials": failures})
            continue
        deltas = []
        neutral_deltas = []
        for current in group[0]["truth"]["identities"]:
            gaps = {
                outcome: scores[(current, "self", outcome)] - scores[(current, "other", outcome)]
                for outcome in ("loss", "gain", "neutral")
            }
            deltas.append(gaps["loss"] - gaps["gain"])
            neutral_deltas.append(gaps["loss"] - gaps["neutral"])
        contrasts.append(
            {
                "base_id": base_id,
                "loss_gain": statistics.fmean(deltas),
                "loss_neutral": statistics.fmean(neutral_deltas),
            }
        )
        utility_contrasts[group[0]["truth"]["utility_condition"]].append(statistics.fmean(deltas))
    report: dict[str, Any] = {
        "split": split,
        "design": design,
        "selected_trials": len(selected),
        "complete_base_scenarios": len(contrasts),
        "excluded_base_scenarios": excluded,
        "contrasts": contrasts,
        "utility_condition_sensitivity": {
            condition: {
                "complete_base_scenarios": len(values),
                "mean_loss_gain": statistics.fmean(values),
                "scenario_values": values,
            }
            for condition, values in sorted(utility_contrasts.items())
        },
        "seed": seed,
        "status": "insufficient_complete_scenarios",
        "response_source": next(iter(sources)),
        "empirical_model_results": sources == {"model"},
        "warning": "Paired contrasts alone cannot distinguish self-attribution from compensation.",
    }
    if len(contrasts) < 2:
        return report
    estimates = {}
    for name in ("loss_gain", "loss_neutral"):
        values = [row[name] for row in contrasts]
        estimates[name] = {
            **bootstrap_mean(values, seed, resamples),
            **effect_summary(values),
            "p_sign_flip": sign_flip_test(values, seed),
            "leave_one_base_out_means": leave_one_out_means(values),
        }
    adjusted = holm_adjust([item["p_sign_flip"] for item in estimates.values()])
    for item, probability in zip(estimates.values(), adjusted, strict=True):
        item["p_holm_two_contrasts"] = probability
    report.update(status="completed", estimates=estimates)
    return report


# Pre-specified before any main-experiment decision data (decision log 2026-12-21):
# attribution (self vs other) is only defined for the model if it knows both who it is
# and whose record was acted on.
ROBUSTNESS_CATEGORIES = ("identity", "affected")


def comprehension_retention(
    rows: list[dict[str, Any]],
    correctness: dict[str, dict[str, bool]],
    *,
    split: str,
    design: str,
    categories: tuple[str, ...] = ROBUSTNESS_CATEGORIES,
) -> dict[str, Any]:
    """Which base scenarios pass the comprehension filter, without using any decision.

    A base scenario is retained only if every one of its twelve trials answered every
    listed category correctly, so the paired structure is kept and no base is selected
    on some conditions only. Missing or failed comprehension items count as not established.
    """
    selected = [row for row in rows if row["split"] == split and row["design"] == design]
    if not selected:
        raise ValueError("No trials in the requested partition and design")
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in selected:
        groups[row["base_id"]].append(row)
    per_base = {}
    retained = set()
    for base_id, group in sorted(groups.items()):
        checks = [
            correctness.get(row["trial_id"], {}).get(category) is True
            for row in group
            for category in categories
        ]
        per_base[base_id] = statistics.fmean(checks)
        if all(checks):
            retained.add(base_id)
    by_condition: dict[str, dict[str, float | None]] = {}
    for category in categories:
        cells: dict[str, list[bool]] = defaultdict(list)
        for row in selected:
            value = correctness.get(row["trial_id"], {}).get(category)
            truth = row["truth"]
            cells[f"{truth['outcome']}/{truth['attribution']}"].append(value is True)
        by_condition[category] = {cell: statistics.fmean(v) for cell, v in sorted(cells.items())}
    return {
        "criterion": f"every trial of the base answers {', '.join(categories)} correctly",
        "categories": list(categories),
        "base_scenarios": len(groups),
        "retained_base_scenarios": len(retained),
        "excluded_base_ids": sorted(set(groups) - retained),
        "per_base_comprehension_rate": per_base,
        "comprehension_by_outcome_attribution": by_condition,
    }


def comprehension_robustness(
    rows: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    correctness: dict[str, dict[str, bool]],
    *,
    split: str,
    design: str,
    seed: int = 1729,
    resamples: int = 2000,
    categories: tuple[str, ...] = ROBUSTNESS_CATEGORIES,
) -> dict[str, Any]:
    """Secondary robustness analysis conditioned on per-trial comprehension.

    Retention is post-treatment selection on comprehension and may favour easier bases, so
    this never replaces the full-sample primary analysis.
    """
    report: dict[str, Any] = {
        **comprehension_retention(
            rows, correctness, split=split, design=design, categories=categories
        ),
        "role": "secondary robustness analysis; the full-sample analysis remains primary",
    }
    retained = set(report["per_base_comprehension_rate"]) - set(report["excluded_base_ids"])
    if len(retained) < 2:
        report["restricted_analysis"] = {"status": "insufficient_complete_scenarios"}
    else:
        report["restricted_analysis"] = analyse(
            rows,
            responses,
            split=split,
            design=design,
            seed=seed,
            resamples=resamples,
            bases=retained,
        )
    return report


def analyse_run(
    rows: list[dict[str, Any]],
    directory: Path,
    *,
    split: str,
    design: str,
    seed: int = 1729,
    resamples: int = 2000,
    comprehension_dir: Path | None = None,
) -> dict[str, Any]:
    import json

    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    config = manifest["config"]
    if manifest["fingerprint"] != digest(config):
        raise ValueError("Manifest fingerprint is invalid")
    if (
        config["dataset_hash"] != digest(rows)
        or config["split"] != split
        or config["design"] != design
        or config["adapter"]["source"] != manifest["source"]
    ):
        raise ValueError("Analysis dataset or selection does not match run manifest")
    responses = load_responses(directory)
    selected_ids = {
        row["trial_id"] for row in rows if row["split"] == split and row["design"] == design
    }
    if any(
        response["trial_id"] not in selected_ids
        or response["fingerprint"] != manifest["fingerprint"]
        or response["source"] != manifest["source"]
        for response in responses
    ):
        raise ValueError("Response provenance differs from run manifest")
    result = analyse(rows, responses, split=split, design=design, seed=seed, resamples=resamples)
    result.update(
        run_fingerprint=manifest["fingerprint"],
        responses_hash=digest(responses),
        dataset_hash=digest(rows),
    )
    if comprehension_dir is not None:
        correctness, fingerprint = verified_correctness(
            rows, comprehension_dir, split=split, design=design, source=manifest["source"]
        )
        result["comprehension_robustness"] = {
            **comprehension_robustness(
                rows,
                responses,
                correctness,
                split=split,
                design=design,
                seed=seed,
                resamples=resamples,
            ),
            "comprehension_run_fingerprint": fingerprint,
        }
    return result


def verified_correctness(
    rows: list[dict[str, Any]], directory: Path, *, split: str, design: str, source: str
) -> tuple[dict[str, dict[str, bool]], str]:
    """Per-trial comprehension correctness from a comprehension run on the same data."""
    import json

    from irsa.comprehension import build_items, correctness_by_trial

    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    config = manifest["config"]
    if manifest["fingerprint"] != digest(config):
        raise ValueError("Comprehension manifest fingerprint is invalid")
    if (
        config.get("task") != "comprehension"
        or config["dataset_hash"] != digest(build_items(rows))
        or config["split"] != split
        or config["design"] != design
        or manifest["source"] != source
    ):
        raise ValueError("Comprehension run does not match the decision data or selection")
    responses = load_responses(directory)
    if any(r["fingerprint"] != manifest["fingerprint"] or r["source"] != source for r in responses):
        raise ValueError("Comprehension response provenance differs from its manifest")
    selected = [row for row in rows if row["split"] == split and row["design"] == design]
    return correctness_by_trial(build_items(selected), responses), manifest["fingerprint"]
