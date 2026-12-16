"""CPU-compatible command line entry points."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path

from irsa.analysis import analyse_run
from irsa.config import GenerationConfig
from irsa.dataset import generate, save
from irsa.runs import MockAdapter, execute, load_responses, write_json
from irsa.validation import simulate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    simulation = commands.add_parser("simulate")
    simulation.add_argument("--trials", type=int, default=1000)
    simulation.add_argument("--seed", type=int, default=1729)
    simulation.add_argument("--output", type=Path)
    dataset = commands.add_parser("generate")
    dataset.add_argument("--config", type=Path)
    dataset.add_argument("--trials", type=int)
    dataset.add_argument("--seed", type=int)
    dataset.add_argument("--output", type=Path)
    dataset.add_argument("--design", choices=("matched_initial", "matched_final"))
    run = commands.add_parser("run", help="Execute explicitly labelled CPU mock integration trials")
    run.add_argument("--dataset", type=Path, required=True)
    run.add_argument("--run-dir", type=Path, required=True)
    run.add_argument("--mock", action="store_true", required=True)
    run.add_argument("--split", required=True)
    run.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    run.add_argument("--seed", type=int, default=1729)
    run.add_argument("--resume", action="store_true")
    run.add_argument("--retry-failed", action="store_true")
    analysis = commands.add_parser("analyse")
    analysis.add_argument("--dataset", type=Path, required=True)
    analysis.add_argument("--run-dir", type=Path, required=True)
    analysis.add_argument("--split", required=True)
    analysis.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    analysis.add_argument("--seed", type=int, default=1729)
    analysis.add_argument("--resamples", type=int, default=2000)
    report = commands.add_parser("report")
    report.add_argument("--run-dir", type=Path, required=True)
    commands.add_parser("environment", aliases=["doctor"])
    args = parser.parse_args()
    try:
        if args.command == "simulate":
            result = simulate(args.trials, args.seed, args.output)
        elif args.command == "generate":
            if args.config is not None:
                if any(
                    getattr(args, field) is not None
                    for field in ("trials", "seed", "design", "output")
                ):
                    parser.error("Use either --config or explicit generation flags")
                config = GenerationConfig.load(args.config)
                result = save(
                    generate(config.base_scenarios * 12, config.seed, config.design), config.output
                )
            else:
                if args.trials is None or args.output is None:
                    parser.error("Generation requires --config or both --trials and --output")
                result = save(
                    generate(
                        args.trials,
                        args.seed if args.seed is not None else 1729,
                        args.design or "matched_final",
                    ),
                    args.output,
                )
        elif args.command == "run":
            rows = read_dataset(args.dataset)
            result = execute(
                rows,
                args.run_dir,
                MockAdapter(args.seed),
                split=args.split,
                design=args.design,
                seed=args.seed,
                resume=args.resume,
                retry_failed=args.retry_failed,
            )
        elif args.command == "analyse":
            result = analyse_run(
                read_dataset(args.dataset),
                args.run_dir,
                split=args.split,
                design=args.design,
                seed=args.seed,
                resamples=args.resamples,
            )
            write_json(args.run_dir / "metrics.json", result)
        elif args.command == "report":
            result = render_report(args.run_dir)
        else:
            result = {"python": platform.python_version(), "platform": platform.platform()}
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


def read_dataset(path: Path) -> list[dict]:
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def render_report(directory: Path) -> dict[str, str]:
    metrics = json.loads((directory / "metrics.json").read_text(encoding="utf-8"))
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if metrics["response_source"] != manifest["source"]:
        raise ValueError("Analysis and manifest source differ")
    from irsa.dataset import digest

    if metrics["run_fingerprint"] != manifest["fingerprint"]:
        raise ValueError("Analysis belongs to a different run")
    if metrics["responses_hash"] != digest(load_responses(directory)):
        raise ValueError("Responses changed after analysis, rerun analyse before reporting")
    source = (
        "Mock integration fixture. No empirical model findings."
        if manifest["source"] == "mock"
        else ("Recorded model scores. Interpret using comprehension and scientific controls.")
    )
    text = f"# Run report\n\n{source}\n\nRun `{manifest['run_id']}`.\n\n"
    text += f"Analysis status is `{metrics['status']}`.\n\n"
    text += f"Complete base scenarios total {metrics['complete_base_scenarios']}.\n"
    text += f"Excluded base scenarios total {len(metrics['excluded_base_scenarios'])}.\n\n"
    text += "```json\n" + json.dumps(metrics.get("estimates", {}), indent=2) + "\n```\n"
    (directory / "report.md").write_text(text, encoding="utf-8")
    return {"report": str(directory / "report.md"), "source": manifest["source"]}


def generate_main() -> None:
    sys.argv.insert(1, "generate")
    main()


if __name__ == "__main__":
    main()
