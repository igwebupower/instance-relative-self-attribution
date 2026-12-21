"""Fit and apply a Jacobian lens in the separate jlens environment.

Run with the jlens clone's own locked environment, never this project's:

    uv run --project <path-to-jacobian-lens> python scripts/jlens_bridge.py fit ...
    uv run --project <path-to-jacobian-lens> python scripts/jlens_bridge.py apply ...

This script does not import irsa. It reads lens_inputs.jsonl written by
`self-attribution export-lens-inputs`, re-tokenizes each text with the jlens
environment's tokenizer and refuses to continue unless the token IDs match the export
exactly, so positions refer to the same tokens the scorer used. Outputs are written
atomically with provenance. See docs/jacobian_lens.md.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from importlib.metadata import version
from pathlib import Path
from typing import Any


def peak_memory_bytes() -> int | None:
    """Peak working set of this process (Windows) or max RSS (POSIX)."""
    if sys.platform == "win32":

        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        if not ctypes.windll.psapi.GetProcessMemoryInfo(
            handle, ctypes.byref(counters), counters.cb
        ):
            return None
        return int(counters.PeakWorkingSetSize)
    try:
        import resource

        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    except (ImportError, OSError):
        return None


def check_revision(revision: str) -> None:
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise SystemExit("A full 40-character lowercase model revision is required")


def jlens_source() -> dict[str, Any]:
    import jlens

    root = Path(jlens.__file__).resolve().parents[1]
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True, stderr=subprocess.DEVNULL
        ).strip()
        dirty = subprocess.check_output(
            ["git", "status", "--porcelain", "--", "jlens"],
            cwd=root,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = None, None
    return {
        "jlens_commit": commit,
        "jlens_package_modified": bool(dirty) if dirty is not None else None,
    }


def environment(device: str = "cpu") -> dict[str, Any]:
    import torch

    return {
        "device": device,
        "device_name": torch.cuda.get_device_name(0) if device == "cuda" else "cpu",
        "cuda_version": torch.version.cuda if device == "cuda" else None,
        "peak_cuda_memory_bytes": (
            int(torch.cuda.max_memory_allocated()) if device == "cuda" else None
        ),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "torch": version("torch"),
        "transformers": version("transformers"),
        **jlens_source(),
    }


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, suffix=".tmp", delete=False, encoding="utf-8", newline="\n"
    ) as stream:
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())
        temporary = stream.name
    os.replace(temporary, path)


def load_model(model_id: str, revision: str, dtype: str, device: str) -> tuple[Any, Any]:
    import jlens
    import torch
    import transformers

    check_revision(revision)
    if device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("CUDA was requested but no CUDA device is available")
    if device == "cuda" and dtype == "bfloat16" and not torch.cuda.is_bf16_supported():
        raise SystemExit("This GPU lacks native bfloat16; use --dtype float16 or float32")
    if dtype == "float16" and device != "cuda":
        raise SystemExit("float16 is supported only with --device cuda")
    torch.manual_seed(0)
    tokenizer = transformers.AutoTokenizer.from_pretrained(model_id, revision=revision)
    hf_model = transformers.AutoModelForCausalLM.from_pretrained(
        model_id, revision=revision, dtype=getattr(torch, dtype), low_cpu_mem_usage=True
    )
    hf_model.to(device)
    hf_model.eval()
    return jlens.from_hf(hf_model, tokenizer), tokenizer


def command_fit(args: argparse.Namespace) -> dict[str, Any]:
    import jlens
    from jlens.examples import load_wikitext_prompts

    if args.output.exists():
        raise SystemExit(f"Refusing to overwrite existing lens {args.output}")
    # jlens writes a resumable checkpoint here after each prompt.
    args.output.parent.mkdir(parents=True, exist_ok=True)
    jlens.configure_logging()
    start = time.perf_counter()
    model, _ = load_model(args.model, args.revision, args.dtype, args.device)
    loaded = time.perf_counter()
    prompts = load_wikitext_prompts(args.prompts)
    if len(prompts) != args.prompts:
        raise SystemExit("Fewer corpus prompts than requested")
    lens = jlens.fit(
        model,
        prompts,
        dim_batch=args.dim_batch,
        max_seq_len=args.max_seq_len,
        checkpoint_path=str(args.output.with_suffix(".ckpt.pt")),
    )
    # Reduced-precision backward passes can overflow; never save a non-finite lens.
    bad = [layer for layer, J in lens.jacobians.items() if not bool(J.isfinite().all())]
    if bad:
        raise SystemExit(f"Non-finite Jacobian entries at source layers {bad}")
    lens.save(str(args.output))
    finished = time.perf_counter()
    metadata = {
        "kind": "jacobian_lens_fit",
        "model_id": args.model,
        "model_revision": args.revision,
        "dtype": args.dtype,
        "n_layers": model.n_layers,
        "d_model": model.d_model,
        "source_layers": list(lens.source_layers),
        "n_prompts": lens.n_prompts,
        "corpus": "Salesforce/wikitext wikitext-103-raw-v1 train (streamed, revision unpinned)",
        "corpus_prompts_sha256": hashlib.sha256(
            json.dumps(prompts, ensure_ascii=False).encode()
        ).hexdigest(),
        "max_seq_len": args.max_seq_len,
        "dim_batch": args.dim_batch,
        "load_seconds": loaded - start,
        "fit_seconds": finished - loaded,
        "fit_seconds_per_prompt": (finished - loaded) / args.prompts,
        "peak_memory_bytes": peak_memory_bytes(),
        "lens_file": str(args.output),
        "lens_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
        "environment": environment(args.device),
        "purpose": args.purpose,
    }
    atomic_write(args.output.with_suffix(".json"), json.dumps(metadata, indent=2))
    return metadata


def command_apply(args: argparse.Namespace) -> dict[str, Any]:
    import jlens
    import torch

    if args.output.exists():
        raise SystemExit(f"Refusing to overwrite existing output {args.output}")
    lens_metadata = json.loads(args.lens.with_suffix(".json").read_text(encoding="utf-8"))
    if (lens_metadata["model_id"], lens_metadata["model_revision"]) != (args.model, args.revision):
        raise SystemExit("Lens was fitted on a different model or revision")
    input_manifest = json.loads((args.inputs.parent / "manifest.json").read_text(encoding="utf-8"))
    if (input_manifest["model_id"], input_manifest["model_revision"]) != (
        args.model,
        args.revision,
    ):
        raise SystemExit("Lens inputs were tokenized for a different model or revision")
    records = [
        json.loads(line)
        for line in args.inputs.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if args.limit is not None:
        records = records[: args.limit]
    start = time.perf_counter()
    model, tokenizer = load_model(args.model, args.revision, args.dtype, args.device)
    lens = jlens.JacobianLens.from_pretrained(str(args.lens))
    layers = lens.source_layers if args.layers is None else args.layers
    output_lines = []
    for record in records:
        input_ids = model.encode(record["text"], max_length=len(record["input_ids"]) + 1)
        if input_ids[0].tolist() != record["input_ids"]:
            raise SystemExit(f"Token IDs differ from export for {record['trial_id']}")
        names = sorted(record["positions"])
        positions = [record["positions"][name] for name in names]
        lens_logits, model_logits, _ = lens.apply(
            model, record["text"], layers=layers, positions=positions, max_seq_len=len(input_ids[0])
        )
        options = [ids[0] for ids in record["option_token_ids"] if len(ids) == 1]
        readout: dict[str, Any] = {}
        for index, name in enumerate(names):
            per_layer = {}
            for layer in layers:
                log_probs = torch.log_softmax(lens_logits[layer][index], dim=-1)
                top = log_probs.topk(args.top_k)
                per_layer[str(layer)] = {
                    "top_ids": top.indices.tolist(),
                    "top_tokens": [tokenizer.decode([i]) for i in top.indices.tolist()],
                    "top_log_probs": [round(v, 5) for v in top.values.tolist()],
                    "option_log_probs": [round(float(log_probs[i]), 5) for i in options],
                }
            final = torch.log_softmax(model_logits[index], dim=-1)
            if not bool(final.isfinite().all()) or not all(
                bool(lens_logits[layer][index].isfinite().all()) for layer in layers
            ):
                raise SystemExit(f"Non-finite logits for {record['trial_id']} at {name}")
            readout[name] = {
                "token_index": record["positions"][name],
                "layers": per_layer,
                "model_option_log_probs": [round(float(final[i]), 5) for i in options],
            }
        output_lines.append(json.dumps({"trial_id": record["trial_id"], "readout": readout}))
    payload = "\n".join(output_lines) + "\n"
    atomic_write(args.output, payload)
    metadata = {
        "kind": "jacobian_lens_apply",
        "model_id": args.model,
        "model_revision": args.revision,
        "dtype": args.dtype,
        "lens_sha256": hashlib.sha256(args.lens.read_bytes()).hexdigest(),
        "lens_fit_purpose": lens_metadata.get("purpose"),
        "inputs_records_hash": input_manifest.get("records_hash"),
        "records": len(records),
        "layers": list(layers),
        "top_k": args.top_k,
        "seconds": time.perf_counter() - start,
        "peak_memory_bytes": peak_memory_bytes(),
        "output_sha256": hashlib.sha256(payload.encode()).hexdigest(),
        "environment": environment(args.device),
    }
    atomic_write(args.output.with_suffix(".json"), json.dumps(metadata, indent=2))
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("fit", "apply"):
        command = commands.add_parser(name)
        command.add_argument("--model", required=True)
        command.add_argument("--revision", required=True)
        command.add_argument(
            "--dtype", choices=("float32", "bfloat16", "float16"), default="float32"
        )
        command.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    fit = commands.choices["fit"]
    fit.add_argument("--prompts", type=int, required=True)
    fit.add_argument("--max-seq-len", type=int, default=128)
    fit.add_argument("--dim-batch", type=int, default=8)
    fit.add_argument("--output", type=Path, required=True, help="Lens .pt path")
    fit.add_argument(
        "--purpose",
        required=True,
        choices=("pipeline_check", "research"),
        help="pipeline_check lenses must not be used for findings",
    )
    apply = commands.choices["apply"]
    apply.add_argument("--lens", type=Path, required=True)
    apply.add_argument("--inputs", type=Path, required=True, help="lens_inputs.jsonl")
    apply.add_argument("--output", type=Path, required=True, help="Readout .jsonl path")
    apply.add_argument("--layers", type=int, nargs="+")
    apply.add_argument("--top-k", type=int, default=10)
    apply.add_argument("--limit", type=int)
    args = parser.parse_args()
    result = command_fit(args) if args.command == "fit" else command_apply(args)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
