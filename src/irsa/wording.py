"""Choose and confirm a prompt wording for one model, on comprehension only.

Two rules exist, each fixed in the decision log before its run. ``retention`` (2026-12-23)
ranks the schema 6 wordings by bases passing the comprehension filter. ``gate`` (2026-12-30)
also considers schema 5 and ranks by the comprehension gate itself. No decision is scored
here, so the wording cannot be chosen for its effect on allocations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from irsa.analysis import (
    ROBUSTNESS_CATEGORIES,
    comprehension_retention,
    verified_correctness,
)
from irsa.comprehension import TARGETS, build_items, summarise, wilson
from irsa.dataset import DESIGNS, WORDINGS
from irsa.runs import load_responses

SELECTION_SPLIT = "development"
SELECTION_DESIGN = "matched_final"
CONFIRMATION_SPLITS = ("validation", "exploration")
SCHEMA_5 = "schema5"
RULES = {"retention": WORDINGS, "gate": (SCHEMA_5, *WORDINGS)}
# The planned filter checks identity and affected only; this adds what happened.
FILTER_WITH_OUTCOME = (*ROBUSTNESS_CATEGORIES, "outcome")


def _load(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _adapter(run: Path) -> dict[str, Any]:
    return json.loads((run / "manifest.json").read_text(encoding="utf-8"))["config"]["adapter"]


def _wording(rows: list[dict[str, Any]]) -> str:
    return rows[0].get("prompt_wording") or SCHEMA_5


def _retention(
    rows: list[dict[str, Any]],
    run: Path,
    *,
    split: str,
    design: str,
    categories: tuple[str, ...] = ROBUSTNESS_CATEGORIES,
) -> tuple[int, int, dict[str, dict[str, float | None]]]:
    correctness, _ = verified_correctness(
        rows, run, split=split, design=design, source=_adapter(run)["source"]
    )
    report = comprehension_retention(
        rows, correctness, split=split, design=design, categories=categories
    )
    return (
        report["retained_base_scenarios"],
        report["base_scenarios"],
        report["comprehension_by_outcome_attribution"],
    )


def _accuracy(summary: dict[str, Any]) -> dict[str, float]:
    return {name: summary["categories"][name]["accuracy"] for name in TARGETS}


def select(scenarios: Path, runs_dir: Path, rule: str = "retention") -> dict[str, Any]:
    """Rank candidates by one recorded rule; ties go to the order in ``RULES``.

    ``retention``: most retained bases, then the best weakest identity or affected cell.
    ``gate``: most targets met, then the best worst margin to a target, then retained bases.
    """
    names = RULES[rule]
    candidates = {}
    adapters = []
    for wording in names:
        rows = _load(scenarios / f"select-{wording}" / "trials.jsonl")
        if _wording(rows) != wording:
            raise ValueError(f"Dataset for {wording} holds a different wording")
        run = runs_dir / f"select-{wording}"
        adapters.append(_adapter(run))
        retained, total, cells = _retention(
            rows, run, split=SELECTION_SPLIT, design=SELECTION_DESIGN
        )
        candidates[wording] = {
            "retained_base_scenarios": retained,
            "base_scenarios": total,
            "weakest_cell_accuracy": min(v for c in cells.values() for v in c.values()),
            "comprehension_by_outcome_attribution": cells,
        }
        if rule == "gate":
            scored = [
                r for r in rows if r["split"] == SELECTION_SPLIT and r["design"] == SELECTION_DESIGN
            ]
            accuracy = _accuracy(summarise(build_items(scored), load_responses(run), scored))
            margins = [accuracy[name] - target for name, target in TARGETS.items()]
            candidates[wording].update(
                accuracy=accuracy,
                targets_met=sum(margin >= 0 for margin in margins),
                worst_margin=min(margins),
            )
    if any(adapter != adapters[0] for adapter in adapters):
        raise ValueError("Candidates were scored with different models or settings")
    keys = {
        "retention": ("retained_base_scenarios", "weakest_cell_accuracy"),
        "gate": ("targets_met", "worst_margin", "retained_base_scenarios"),
    }[rule]
    # max keeps the first of equal candidates, which is the recorded order.
    chosen = max(names, key=lambda w: tuple(candidates[w][key] for key in keys))
    return {
        "kind": "wording_selection",
        "rule": rule,
        "source": adapters[0]["source"],
        "chosen": chosen,
        "candidates": candidates,
    }


def confirm(scenarios: Path, runs_dir: Path) -> dict[str, Any]:
    """Comprehension gate for the chosen wording, separately for each matching design."""
    selection = json.loads((runs_dir / "wording_select.json").read_text(encoding="utf-8"))
    designs: dict[str, Any] = {}
    adapters = [_adapter(runs_dir / f"select-{selection['chosen']}")]
    for design in DESIGNS:
        rows = _load(scenarios / f"confirm-{design}" / "trials.jsonl")
        if _wording(rows) != selection["chosen"]:
            raise ValueError("Confirmation data do not use the chosen wording")
        retained = retained_with_outcome = total = 0
        responses: list[dict[str, Any]] = []
        cells = {}
        for split in CONFIRMATION_SPLITS:
            run = runs_dir / f"confirm-{design}-{split}"
            adapters.append(_adapter(run))
            kept, bases, cells[split] = _retention(rows, run, split=split, design=design)
            retained, total = retained + kept, total + bases
            retained_with_outcome += _retention(
                rows, run, split=split, design=design, categories=FILTER_WITH_OUTCOME
            )[0]
            responses += load_responses(run)
        scored = [row for row in rows if row["split"] in CONFIRMATION_SPLITS]
        summary = summarise(build_items(scored), responses, scored)
        accuracy = _accuracy(summary)
        designs[design] = {
            "accuracy": accuracy,
            "summary": summary,
            "comprehension_by_split": cells,
            "retained_base_scenarios": retained,
            "retained_with_outcome": retained_with_outcome,
            "base_scenarios": total,
            "retention_wilson_95": wilson(retained, total),
            "meets_gate": all(accuracy[name] >= target for name, target in TARGETS.items())
            and summary["environment_access_violations"] == 0
            and summary["failed"] == summary["missing"] == 0,
        }
    if any(adapter != adapters[0] for adapter in adapters):
        raise ValueError("Runs used different models or settings")
    return {
        "kind": "wording_confirmation",
        "source": adapters[0]["source"],
        "wording": selection["chosen"],
        "targets": TARGETS,
        "designs": designs,
        "meets_gate": all(entry["meets_gate"] for entry in designs.values()),
    }
