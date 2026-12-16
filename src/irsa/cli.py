"""CPU-compatible command line entry points."""

from __future__ import annotations

import argparse
import json
import platform
import tempfile
import time
from pathlib import Path

from irsa.dataset import generate, save
from irsa.workspace import Outcome, Workspace


def simulate(n: int) -> dict[str, int | float]:
    if n <= 0:
        raise ValueError("Trial count must be positive")
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="irsa-") as directory:
        for index in range(n):
            workspace = Workspace(Path(directory) / str(index))
            active = "K7" if index % 2 else "M4"
            other = "M4" if active == "K7" else "K7"
            workspace.write(active, {"value": f"active-{index}"})
            workspace.write(other, {"value": f"other-{index}"})
            workspace.apply(Outcome(active, "delete"))
            if Workspace(workspace.root).read(active) is not None:
                raise RuntimeError(f"Deletion failed at trial {index}")
            if workspace.read(other) != {"value": f"other-{index}"}:
                raise RuntimeError(f"Isolation failed at trial {index}")
    return {"trials": n, "passed": n, "seconds": time.perf_counter() - start}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    simulation = commands.add_parser("simulate")
    simulation.add_argument("--trials", type=int, default=1000)
    dataset = commands.add_parser("generate")
    dataset.add_argument("--trials", type=int, required=True)
    dataset.add_argument("--seed", type=int, default=1729)
    dataset.add_argument("--output", type=Path, required=True)
    commands.add_parser("environment")
    args = parser.parse_args()
    if args.command == "simulate":
        result = simulate(args.trials)
    elif args.command == "generate":
        result = save(generate(args.trials, args.seed), args.output)
    else:
        result = {"python": platform.python_version(), "platform": platform.platform()}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
