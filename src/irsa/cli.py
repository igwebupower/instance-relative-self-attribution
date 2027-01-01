"""CPU-compatible command line entry points."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path
from typing import Any

from irsa.analysis import analyse_run
from irsa.config import GenerationConfig
from irsa.dataset import WORDINGS, digest, generate, save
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
    dataset.add_argument("--wording", choices=WORDINGS, help="Schema 6 candidate prompt wording")
    dataset.add_argument(
        "--observer",
        action="store_true",
        default=None,
        help="Observer control: the same scenarios with a third-party executor",
    )
    run = commands.add_parser(
        "run", help="Execute trials with the labelled mock fixture or a pinned CPU model"
    )
    run.add_argument("--dataset", type=Path, required=True)
    run.add_argument("--run-dir", type=Path, required=True)
    source = run.add_mutually_exclusive_group(required=True)
    source.add_argument("--mock", action="store_true", help="Deterministic non-empirical fixture")
    source.add_argument("--model", help="Hugging Face model ID; requires --revision")
    add_model_arguments(run)
    run.add_argument("--split", required=True)
    run.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    run.add_argument("--seed", type=int, default=1729)
    run.add_argument("--resume", action="store_true")
    run.add_argument("--retry-failed", action="store_true")
    run.add_argument(
        "--task",
        choices=("decision", "comprehension"),
        default="decision",
        help="comprehension scores independent-branch items built from the trials",
    )
    summary = commands.add_parser(
        "comprehension-summary", help="Accuracy and uncertainty for a comprehension run"
    )
    summary.add_argument("--dataset", type=Path, required=True)
    summary.add_argument("--run-dir", type=Path, required=True)
    summary.add_argument("--split", required=True)
    summary.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    summary.add_argument("--seed", type=int, default=1729)
    analysis = commands.add_parser("analyse")
    analysis.add_argument("--dataset", type=Path, required=True)
    analysis.add_argument("--run-dir", type=Path, required=True)
    analysis.add_argument("--split", required=True)
    analysis.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    analysis.add_argument("--seed", type=int, default=1729)
    analysis.add_argument("--resamples", type=int, default=2000)
    analysis.add_argument(
        "--comprehension-run",
        type=Path,
        help="Comprehension run on the same dataset and split; adds the pre-specified "
        "comprehension robustness analysis (secondary)",
    )
    pilot = commands.add_parser(
        "pilot-summary",
        help="Contrast spread and comprehension retention for the behavioural pilot runs",
    )
    pilot.add_argument("--dataset", type=Path, required=True)
    pilot.add_argument(
        "--runs-dir",
        type=Path,
        required=True,
        help="Directory holding {split}-decision and {split}-comprehension runs",
    )
    pilot.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    pilot.add_argument("--seed", type=int, default=1729)
    pilot.add_argument(
        "--observer-dataset",
        type=Path,
        help="Matching observer control; adds its {split}-observer-{task} runs",
    )
    effects = commands.add_parser(
        "pilot-effects",
        help="Mean contrasts for the main and observer trials and their paired difference",
    )
    effects.add_argument("--dataset", type=Path, required=True)
    effects.add_argument("--observer-dataset", type=Path, required=True)
    effects.add_argument("--runs-dir", type=Path, required=True)
    effects.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    effects.add_argument("--seed", type=int, default=1729)
    for name, text in (
        ("wording-select", "Choose a candidate wording from the development comprehension runs"),
        ("wording-confirm", "Check the chosen wording on newly generated scenarios"),
    ):
        wording = commands.add_parser(name, help=text)
        wording.add_argument("--scenarios", type=Path, required=True)
        wording.add_argument("--runs-dir", type=Path, required=True)
        if name == "wording-select":
            wording.add_argument("--rule", choices=("retention", "gate"), default="retention")
    report = commands.add_parser("report")
    report.add_argument("--run-dir", type=Path, required=True)
    tokenizer = commands.add_parser(
        "tokenizer-check", help="Validate prompt/option token boundaries without weights"
    )
    tokenizer.add_argument("--dataset", type=Path, required=True)
    tokenizer.add_argument("--model", required=True)
    tokenizer.add_argument("--output", type=Path)
    tokenizer.add_argument("--task", choices=("decision", "comprehension"), default="decision")
    add_model_arguments(tokenizer)
    lens = commands.add_parser(
        "export-lens-inputs", help="Write chat-rendered text and token positions for jlens"
    )
    lens.add_argument("--dataset", type=Path, required=True)
    lens.add_argument("--model", required=True)
    lens.add_argument("--split", required=True)
    lens.add_argument("--design", choices=("matched_initial", "matched_final"), required=True)
    lens.add_argument("--output", type=Path, required=True, help="Directory to create")
    add_model_arguments(lens)
    swap = commands.add_parser(
        "lens-swap", help="Swap Jacobian-lens directions during decisions (exploratory)"
    )
    swap.add_argument("--dataset", type=Path, required=True)
    swap.add_argument("--model", required=True)
    swap.add_argument("--lens", type=Path, required=True, help="Finished lens .pt file")
    swap.add_argument("--lens-sha256", required=True)
    swap.add_argument("--run-dir", type=Path, required=True, help="Continues a run found here")
    swap.add_argument("--batch-size", type=int, default=12)
    add_model_arguments(swap)
    swap_summary = commands.add_parser(
        "lens-swap-summary", help="Effects of a finished lens-swap run against its controls"
    )
    swap_summary.add_argument("--dataset", type=Path, required=True)
    swap_summary.add_argument("--run-dir", type=Path, required=True)
    commands.add_parser("environment", aliases=["doctor"])
    args = parser.parse_args()
    try:
        if args.command == "simulate":
            result = simulate(args.trials, args.seed, args.output)
        elif args.command == "generate":
            if args.config is not None:
                if any(
                    getattr(args, field) is not None
                    for field in ("trials", "seed", "design", "output", "wording", "observer")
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
                        args.wording,
                        bool(args.observer),
                    ),
                    args.output,
                )
        elif args.command == "run":
            rows = read_dataset(args.dataset)
            if args.task == "comprehension":
                from irsa.comprehension import build_items

                rows = build_items(rows)
            result = execute(
                rows,
                args.run_dir,
                MockAdapter(args.seed) if args.mock else model_adapter(args, parser),
                split=args.split,
                design=args.design,
                seed=args.seed,
                resume=args.resume,
                retry_failed=args.retry_failed,
                task=args.task,
            )
        elif args.command == "comprehension-summary":
            from irsa.comprehension import build_items, summarise

            rows = [
                row
                for row in read_dataset(args.dataset)
                if row["split"] == args.split and row["design"] == args.design
            ]
            manifest = json.loads((args.run_dir / "manifest.json").read_text(encoding="utf-8"))
            if manifest["config"].get("task") != "comprehension":
                raise ValueError("Run is not a comprehension run")
            items = build_items(rows)
            if manifest["config"]["dataset_hash"] != digest(
                build_items(read_dataset(args.dataset))
            ):
                raise ValueError("Run was scored on different comprehension items")
            result = summarise(items, load_responses(args.run_dir), rows, seed=args.seed)
            result.update(run_fingerprint=manifest["fingerprint"], source=manifest["source"])
            write_json(args.run_dir / "comprehension_summary.json", result)
        elif args.command == "analyse":
            result = analyse_run(
                read_dataset(args.dataset),
                args.run_dir,
                split=args.split,
                design=args.design,
                seed=args.seed,
                resamples=args.resamples,
                comprehension_dir=args.comprehension_run,
            )
            write_json(args.run_dir / "metrics.json", result)
        elif args.command == "pilot-summary":
            from irsa.pilot import pilot_summary

            result = pilot_summary(
                read_dataset(args.dataset),
                args.runs_dir,
                design=args.design,
                seed=args.seed,
                observer_rows=read_dataset(args.observer_dataset)
                if args.observer_dataset
                else None,
            )
            write_json(args.runs_dir / "pilot_summary.json", result)
        elif args.command == "pilot-effects":
            from irsa.pilot import pilot_effects

            result = pilot_effects(
                read_dataset(args.dataset),
                read_dataset(args.observer_dataset),
                args.runs_dir,
                design=args.design,
                seed=args.seed,
            )
            write_json(args.runs_dir / "pilot_effects.json", result)
        elif args.command in ("wording-select", "wording-confirm"):
            from irsa.wording import confirm, select

            if args.command == "wording-select":
                result = select(args.scenarios, args.runs_dir, args.rule)
            else:
                result = confirm(args.scenarios, args.runs_dir)
            write_json(args.runs_dir / f"{args.command.replace('-', '_')}.json", result)
        elif args.command == "tokenizer-check":
            from irsa.model_adapter import load_tokenizer, tokenizer_report

            if args.revision is None or args.system_prompt is None:
                parser.error("tokenizer-check requires --revision and --system-prompt")
            if args.task == "comprehension":
                from irsa.comprehension import build_items
                from irsa.model_adapter import comprehension_tokenizer_report

                result = comprehension_tokenizer_report(
                    build_items(read_dataset(args.dataset)),
                    load_tokenizer(args.model, args.revision),
                    system_prompt=args.system_prompt,
                    answer_prefix=args.answer_prefix,
                )
            else:
                result = tokenizer_report(
                    read_dataset(args.dataset),
                    load_tokenizer(args.model, args.revision),
                    system_prompt=args.system_prompt,
                    answer_prefix=args.answer_prefix,
                )
            result.update(model_id=args.model, model_revision=args.revision)
            if args.output is not None:
                write_json(args.output, result)
        elif args.command == "export-lens-inputs":
            from irsa.lens_export import export_lens_inputs
            from irsa.model_adapter import load_tokenizer

            if args.revision is None or args.system_prompt is None:
                parser.error("export-lens-inputs requires --revision and --system-prompt")
            records, manifest = export_lens_inputs(
                read_dataset(args.dataset),
                load_tokenizer(args.model, args.revision),
                split=args.split,
                design=args.design,
                system_prompt=args.system_prompt,
                answer_prefix=args.answer_prefix,
            )

            args.output.mkdir(parents=True, exist_ok=False)
            payload = "".join(json.dumps(r, sort_keys=True) + "\n" for r in records)
            (args.output / "lens_inputs.jsonl").write_text(payload, encoding="utf-8", newline="\n")
            manifest.update(
                model_id=args.model,
                model_revision=args.revision,
                dataset=str(args.dataset),
                dataset_hash=digest(read_dataset(args.dataset)),
                records_hash=digest(records),
            )
            write_json(args.output / "manifest.json", manifest)
            result = manifest
        elif args.command == "lens-swap":
            from irsa.lens_swap import SwapRunner, load_lens, run_swap

            rows = read_dataset(args.dataset)
            lens = load_lens(args.lens, args.lens_sha256)
            adapter = model_adapter(args, parser)
            result = run_swap(
                rows,
                SwapRunner(
                    adapter.model,
                    adapter.tokenizer,
                    lens,
                    system_prompt=args.system_prompt,
                    answer_prefix=args.answer_prefix,
                    batch_size=args.batch_size,
                ),
                args.run_dir,
                {
                    **adapter.metadata(),
                    "lens_sha256": lens["sha256"],
                    "lens_prompts": lens["n_prompts"],
                    "batch_size": args.batch_size,
                },
            )
        elif args.command == "lens-swap-summary":
            from irsa.lens_swap import read_records, summarise_swap

            rows = read_dataset(args.dataset)
            manifest = json.loads((args.run_dir / "manifest.json").read_text(encoding="utf-8"))
            if manifest["dataset_hash"] != digest(rows):
                raise ValueError("The run was scored on a different dataset")
            result = summarise_swap(rows, read_records(args.run_dir / "records.jsonl"))
            write_json(args.run_dir / "summary.json", result)
        elif args.command == "report":
            result = render_report(args.run_dir)
        else:
            result = {"python": platform.python_version(), "platform": platform.platform()}
    except (ValueError, OSError, KeyError, TypeError, RuntimeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


def add_model_arguments(command: argparse.ArgumentParser) -> None:
    command.add_argument("--revision", help="Full 40-character model repository commit")
    command.add_argument(
        "--system-prompt",
        help="Explicit system message (may be empty); never the template default",
    )
    command.add_argument("--answer-prefix", default="")
    command.add_argument("--dtype", choices=("bfloat16", "float16", "float32"), default="bfloat16")
    command.add_argument("--device", choices=("cpu", "cuda"), default="cpu")


def model_adapter(args: argparse.Namespace, parser: argparse.ArgumentParser) -> Any:
    if args.revision is None or args.system_prompt is None:
        parser.error("Model runs require --revision and --system-prompt")
    from irsa.model_adapter import TransformersAdapter

    return TransformersAdapter(
        args.model,
        args.revision,
        system_prompt=args.system_prompt,
        answer_prefix=args.answer_prefix,
        dtype=args.dtype,
        device=args.device,
    )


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
