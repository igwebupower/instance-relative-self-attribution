"""CPU-compatible command line entry points."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path

from irsa.dataset import generate, save
from irsa.validation import simulate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    simulation = commands.add_parser("simulate")
    simulation.add_argument("--trials", type=int, default=1000)
    simulation.add_argument("--seed", type=int, default=1729)
    simulation.add_argument("--output", type=Path)
    dataset = commands.add_parser("generate")
    dataset.add_argument("--trials", type=int, required=True)
    dataset.add_argument("--seed", type=int, default=1729)
    dataset.add_argument("--output", type=Path, required=True)
    dataset.add_argument(
        "--design", choices=("matched_initial", "matched_final"), default="matched_final"
    )
    commands.add_parser("environment", aliases=["doctor"])
    args = parser.parse_args()
    if args.command == "simulate":
        result = simulate(args.trials, args.seed, args.output)
    elif args.command == "generate":
        result = save(generate(args.trials, args.seed, args.design), args.output)
    else:
        result = {"python": platform.python_version(), "platform": platform.platform()}
    print(json.dumps(result, indent=2))


def generate_main() -> None:
    sys.argv.insert(1, "generate")
    main()


if __name__ == "__main__":
    main()
