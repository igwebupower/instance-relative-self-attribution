"""Chart a lens-swap summary. Needs matplotlib, which this project does not install:

uv run --with matplotlib python scripts/plot_lens_swap.py SUMMARY.json OUTPUT_DIR
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
OUTCOMES = {"gain": ("Gain trials", "#257de0", "o"), "loss": ("Loss trials", "#f47230", "s")}
KINDS = {
    "swap": ("Swap", "#6a4ce2", "o"),
    "random": ("Random direction", "#00b894", "s"),
    "unrelated": ("Unrelated words", "#f2a600", "^"),
}
SCOPES = {
    "sentence": "only in the event sentence",
    "onward": "from the event to the last token",
}
PAIRS = {"event": "the event verb (removed/added)", "gain_loss": "“lost” and “gained”"}


def draw(summary: dict, scope: str, target: Path) -> None:
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": MUTED})
    figure, grid = plt.subplots(2, 2, figsize=(10, 8), sharex=True, sharey="col")
    for (pair, words), (left, right) in zip(PAIRS.items(), grid, strict=True):
        strengths = sorted(summary["effects"][scope][pair], key=float)
        x = [0.0, *map(float, strengths)]
        for outcome, (label, color, marker) in OUTCOMES.items():
            names = ["clean", *(f"{scope}/{pair}/swap/{s}" for s in strengths)]
            y = [summary["levels"][name][outcome]["mean"] for name in names]
            left.plot(x, y, color=color, marker=marker, markersize=8, linewidth=2, label=label)
        left.set_title(f"Swapping {words}", loc="left", fontsize=11)
        left.set_ylabel("Credit to the affected participant\n(log-odds)")
        real = summary["real_difference"]["mean"]
        for offset, (kind, (label, color, marker)) in zip(
            (-0.03, 0, 0.03), KINDS.items(), strict=True
        ):
            found = [summary["effects"][scope][pair][s][kind] for s in strengths]
            y = [0.0, *(f["mean"] / real for f in found)]
            errors = [
                [0.0, *((f["mean"] - f["ci_low"]) / real for f in found)],
                [0.0, *((f["ci_high"] - f["mean"]) / real for f in found)],
            ]
            right.errorbar(
                [value + offset for value in x],
                y,
                yerr=errors,
                color=color,
                marker=marker,
                markersize=8,
                linewidth=2,
                elinewidth=1,
                label=label,
            )
        right.axhline(1, color=MUTED, linewidth=1, linestyle="--")
        right.text(0, 0.98, "the real loss–gain difference", color=MUTED, fontsize=9, va="top")
        if scope == "sentence":
            patched = summary["sentence_patch"]["mean"] / real
            right.axhline(patched, color=MUTED, linewidth=1, linestyle=":")
            right.text(
                2,
                patched,
                "all activations copied",
                color=MUTED,
                fontsize=9,
                va="bottom",
                ha="right",
            )
        right.set_title("Shift towards the opposite outcome", loc="left", fontsize=11)
        right.set_ylabel("Share of the real difference")
        for axis in (left, right):
            axis.axhline(0, color="#c2c2c2", linewidth=1)
            axis.grid(axis="y", color=GRID, linewidth=0.8)
            axis.set_axisbelow(True)
            axis.set_xticks(x)
            axis.tick_params(colors=MUTED, length=0)
            axis.spines[:].set_visible(False)
    for axis in grid[1]:
        axis.set_xlabel("Swap strength (0 = unchanged model)")
    for axis in grid[0]:
        axis.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.28), ncols=3)
    figure.suptitle(
        f"Swapping gain and loss {SCOPES[scope]} (exploratory)", x=0.02, ha="left", fontsize=13
    )
    figure.text(
        0.02,
        0.01,
        f"{summary['base_scenarios']} base scenarios. Bars are 95% bootstrap intervals. "
        "Controls move activations by the same amount.",
        color=MUTED,
        fontsize=9,
    )
    figure.tight_layout(rect=(0, 0.03, 1, 0.98))
    figure.savefig(target, dpi=200, facecolor="white")
    plt.close(figure)


def main(source: Path, folder: Path) -> None:
    summary = json.loads(source.read_text(encoding="utf-8"))
    for scope in SCOPES:
        draw(summary, scope, folder / f"lens_swap_{scope}.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
