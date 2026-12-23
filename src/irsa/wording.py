"""Choose and confirm a schema 6 prompt wording on comprehension only.

The rule is fixed in the decision log (2026-12-23). No decision is scored here, so the
wording cannot be chosen for its effect on allocations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from irsa.analysis import comprehension_retention, verified_correctness
from irsa.comprehension import TARGETS, build_items, summarise, wilson
from irsa.dataset import DESIGNS, WORDINGS
from irsa.runs import load_responses

SELECTION_SPLIT = "development"
SELECTION_DESIGN = "matched_final"
CONFIRMATION_SPLITS = ("validation", "exploration")


def _load(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def _adapter(run: Path) -> dict[str, Any]:
    return json.loads((run / "manifest.json").read_text(encoding="utf-8"))["config"]["adapter"]


def _retention(
    rows: list[dict[str, Any]], run: Path, *, split: str, design: str
) -> tuple[int, int, dict[str, dict[str, float | None]]]:
    correctness, _ = verified_correctness(
        rows, run, split=split, design=design, source=_adapter(run)["source"]
    )
    report = comprehension_retention(rows, correctness, split=split, design=design)
    return (
        report["retained_base_scenarios"],
        report["base_scenarios"],
        report["comprehension_by_outcome_attribution"],
    )


def select(scenarios: Path, runs_dir: Path) -> dict[str, Any]:
    """Most retained bases, then best weakest cell, then the order in ``WORDINGS``."""
    candidates = {}
    adapters = []
    for wording in WORDINGS:
        rows = _load(scenarios / f"select-{wording}" / "trials.jsonl")
        if rows[0].get("prompt_wording") != wording:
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
    if any(adapter != adapters[0] for adapter in adapters):
        raise ValueError("Candidates were scored with different models or settings")
    chosen = max(
        WORDINGS,
        key=lambda w: (
            candidates[w]["retained_base_scenarios"],
            candidates[w]["weakest_cell_accuracy"],
            -WORDINGS.index(w),
        ),
    )
    return {
        "kind": "wording_selection",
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
        if rows[0].get("prompt_wording") != selection["chosen"]:
            raise ValueError("Confirmation data do not use the chosen wording")
        retained = total = 0
        responses: list[dict[str, Any]] = []
        cells = {}
        for split in CONFIRMATION_SPLITS:
            run = runs_dir / f"confirm-{design}-{split}"
            adapters.append(_adapter(run))
            kept, bases, cells[split] = _retention(rows, run, split=split, design=design)
            retained, total = retained + kept, total + bases
            responses += load_responses(run)
        scored = [row for row in rows if row["split"] in CONFIRMATION_SPLITS]
        summary = summarise(build_items(scored), responses, scored)
        accuracy = {name: summary["categories"][name]["accuracy"] for name in TARGETS}
        designs[design] = {
            "accuracy": accuracy,
            "summary": summary,
            "comprehension_by_split": cells,
            "retained_base_scenarios": retained,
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
