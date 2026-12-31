"""Sample size and simulated power from the behavioural pilot's spread.

Uses residuals centred within each split and never prints mean contrasts. Needs NumPy:

    uv run --with numpy python scripts/pilot_power.py --runs-root artifacts/runs
    uv run --with numpy python scripts/pilot_power.py --runs-root artifacts/runs --prefix repeat

The second form reads the repeat pilot and also sizes the paired difference between the main
and observer trials (decision log 2026-12-31).

Each contrast is tested at two-sided alpha 0.025, the strictest step of the two-contrast
Holm adjustment. Sample sizes come from the normal approximation; power is then simulated
with the study's sign-flip test on resampled, randomly signed residuals.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np

from irsa.analysis import analyse_run
from irsa.cli import read_dataset
from irsa.pilot import CONTRASTS, PILOT_SPLITS, paired_contrasts

ALPHA = 0.025
DESIGNS = {"final": "matched_final", "initial": "matched_initial"}


def bases_needed(sd: float, effect: float, power: float) -> int:
    z = NormalDist().inv_cdf(1 - ALPHA / 2) + NormalDist().inv_cdf(power)
    n = math.ceil((z * sd / effect) ** 2)
    return n + n % 2


def simulated_power(
    residuals: np.ndarray, n: int, effect: float, rng: np.random.Generator, sims: int, flips: int
) -> float:
    signs = rng.choice([-1.0, 1.0], size=(flips, n)).astype(np.float32)
    draws = rng.choice(residuals, size=(sims, n)) * rng.choice([-1, 1], size=(sims, n))
    values = (draws + effect).astype(np.float32)
    extreme = np.abs(values @ signs.T) >= np.abs(values.sum(axis=1))[:, None] - 1e-6
    return float(((extreme.sum(axis=1) + 1) / (flips + 1) <= ALPHA).mean())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, required=True)
    parser.add_argument("--scenarios", type=Path, default=Path("artifacts/scenarios"))
    parser.add_argument("--prefix", choices=("pilot", "repeat"), default="pilot")
    parser.add_argument("--effects", type=float, nargs="+", default=[0.2, 0.3, 0.5])
    parser.add_argument("--power", type=float, default=0.9)
    parser.add_argument("--simulations", type=int, default=1500)
    parser.add_argument("--flips", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=1729)
    args = parser.parse_args()
    for suffix, design in DESIGNS.items():
        name = f"{args.prefix}-{suffix}"
        rng = np.random.default_rng(args.seed)
        rows = read_dataset(args.scenarios / name / "trials.jsonl")
        summary = json.loads((args.runs_root / name / "pilot_summary.json").read_text())
        spreads = {contrast: summary["contrast_spread"][contrast] for contrast in CONTRASTS}
        observer = None
        if args.prefix == "repeat":
            observer = read_dataset(args.scenarios / f"{name}-observer" / "trials.jsonl")
            spreads["difference_loss_gain"] = summary["observer_control"]["contrast_spread"][
                "difference"
            ]["loss_gain"]
        residuals: dict[str, list[float]] = {contrast: [] for contrast in spreads}
        for split in PILOT_SPLITS:
            run = args.runs_root / name / f"{split}-decision"
            contrasts = analyse_run(rows, run, split=split, design=design, resamples=100)[
                "contrasts"
            ]
            if observer is not None:
                paired = paired_contrasts(
                    rows, observer, args.runs_root / name, split=split, design=design
                )
                contrasts = [
                    {**b["main"], "difference_loss_gain": b["difference"]["loss_gain"]}
                    for b in paired.values()
                ]
            for contrast in spreads:
                values = np.array([item[contrast] for item in contrasts])
                scale = math.sqrt(len(values) / (len(values) - 1))
                residuals[contrast] += list((values - values.mean()) * scale)
        for contrast in spreads:
            entry = spreads[contrast]["all_bases"]
            sd, upper = entry["pooled_within_split_sd"], entry["sd_bootstrap_95"]["ci_high"]
            for effect in args.effects:
                for label, value in (("measured", sd), ("upper", upper)):
                    n = bases_needed(value, effect, args.power)
                    power = simulated_power(
                        np.array(residuals[contrast]) * value / sd,
                        n,
                        effect,
                        rng,
                        args.simulations,
                        args.flips,
                    )
                    print(
                        f"{design} {contrast} effect={effect} {label} SD={value:.3f} "
                        f"bases={n} simulated power={power:.2f}",
                        flush=True,
                    )


if __name__ == "__main__":
    main()
