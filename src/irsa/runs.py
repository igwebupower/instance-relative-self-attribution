"""Atomic, resumable experiment records with explicitly labelled mock execution."""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import statistics
import subprocess
import tempfile
import time
from dataclasses import asdict
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, Protocol

from irsa.comprehension import check_choice_scores, validate_items
from irsa.dataset import digest, validate
from irsa.statistics import OptionScores


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", dir=path.parent, suffix=".tmp", delete=False, encoding="utf-8", newline="\n"
        ) as stream:
            temporary = Path(stream.name)
            json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class ScoringAdapter(Protocol):
    def metadata(self) -> dict[str, Any]: ...

    def score_options(self, prompt: str, options: list[str]) -> OptionScores: ...

    def score_choices(self, prompt: str, options: list[str]) -> list[float]: ...


class MockAdapter:
    """Deterministic fixture. Scores depend on visible prompt bytes only."""

    def __init__(self, seed: int = 1729) -> None:
        self.seed = seed

    def metadata(self) -> dict[str, Any]:
        return {
            "source": "mock",
            "adapter": "hash_fixture_v1",
            "seed": self.seed,
            "model_id": None,
            "model_revision": None,
            "device": "cpu",
        }

    def score_options(self, prompt: str, options: list[str]) -> OptionScores:
        if options != ["A", "B"]:
            raise ValueError("Mock fixture requires A/B choices")
        value = int(hashlib.sha256(f"{self.seed}:{prompt}".encode()).hexdigest()[:8], 16)
        p_a = 0.1 + 0.8 * value / 0xFFFFFFFF
        return OptionScores(math.log(0.8 * p_a), math.log(0.8 * (1 - p_a)))

    def score_choices(self, prompt: str, options: list[str]) -> list[float]:
        if len(options) < 2 or len(set(options)) != len(options):
            raise ValueError("At least two distinct options are required")
        weights = [
            1 + int(hashlib.sha256(f"{self.seed}:{prompt}:{option}".encode()).hexdigest()[:8], 16)
            for option in options
        ]
        return [math.log(0.8 * weight / sum(weights)) for weight in weights]


def code_hash() -> str:
    root = Path(__file__).resolve().parent
    files = sorted(root.rglob("*.py"))
    hasher = hashlib.sha256()
    for path in files:
        hasher.update(path.relative_to(root).as_posix().encode())
        hasher.update(path.read_bytes())
    return hasher.hexdigest()


def environment() -> dict[str, Any]:
    packages: dict[str, str | None] = {}
    for name in ("instance-relative-self-attribution", "PyYAML", "torch", "transformers"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": packages,
    }


def git_state() -> dict[str, Any]:
    root = Path(__file__).resolve().parents[2]
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, stderr=subprocess.DEVNULL, text=True
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=root, stderr=subprocess.DEVNULL, text=True
            ).strip()
        )
    except (OSError, subprocess.CalledProcessError):
        return {"git_commit": None, "git_dirty": None}
    return {"git_commit": commit, "git_dirty": dirty}


def load_responses(directory: Path) -> list[dict[str, Any]]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((directory / "responses").glob("*.json"))
    ]


def resource_usage(adapter: ScoringAdapter) -> dict[str, Any] | None:
    usage = getattr(adapter, "resource_usage", None)
    return None if usage is None else usage()


def timing_summary(latencies: list[float]) -> dict[str, float | int | None]:
    """Per-trial scoring latency. The first trial includes warm-up and is reported apart."""
    steady = latencies[1:]
    return {
        "scoring_seconds_total": sum(latencies),
        "first_trial_seconds": latencies[0] if latencies else None,
        "steady_trials": len(steady),
        "steady_median_seconds": statistics.median(steady) if steady else None,
        "steady_mean_seconds": statistics.fmean(steady) if steady else None,
        "steady_max_seconds": max(steady) if steady else None,
        "steady_trials_per_second": len(steady) / sum(steady) if steady and sum(steady) else None,
    }


def execute(
    rows: list[dict[str, Any]],
    directory: Path,
    adapter: ScoringAdapter,
    *,
    split: str,
    design: str,
    seed: int = 1729,
    resume: bool = False,
    retry_failed: bool = False,
    task: str = "decision",
) -> dict[str, Any]:
    """Score decision trials (A/B) or comprehension items (lettered options)."""
    if retry_failed and not resume:
        raise ValueError("Retrying failed trials requires resume")
    if task == "decision":
        validate(rows)
    elif task == "comprehension":
        validate_items(rows)
    else:
        raise ValueError("Task must be decision or comprehension")
    selected = [row for row in rows if row["split"] == split and row["design"] == design]
    if not selected:
        raise ValueError("No trials in the requested partition and design")
    metadata = adapter.metadata()
    if metadata.get("source") not in ("mock", "model"):
        raise ValueError("Adapter must declare mock or model source")
    if metadata["source"] == "model" and not metadata.get("model_revision"):
        raise ValueError("Real model execution requires a pinned revision")
    config = {
        "task": task,
        "dataset_hash": digest(rows),
        "split": split,
        "design": design,
        "seed": seed,
        "adapter": metadata,
        "code_hash": code_hash(),
        "environment": environment(),
    }
    fingerprint = digest(config)
    if not resume:
        directory.mkdir(parents=True, exist_ok=False)
    elif not (directory / "manifest.json").exists():
        raise ValueError("Resume requires an existing manifest")
    lock = directory / ".lock"
    # A stale lock after process termination requires inspection before manual removal.
    with lock.open("x", encoding="utf-8") as stream:
        stream.write(str(os.getpid()))
    manifest_path = directory / "manifest.json"
    try:
        if resume:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (
                manifest["fingerprint"] != fingerprint
                or digest(manifest["config"]) != fingerprint
                or manifest["source"] != metadata["source"]
            ):
                raise ValueError("Resume configuration, dataset, adapter or code differs")
        else:
            manifest = {
                "run_id": directory.name,
                "fingerprint": fingerprint,
                "config": config,
                **git_state(),
                "python_version": platform.python_version(),
                "platform": platform.platform(),
                "started_at": datetime.now(UTC).isoformat(),
                "source": metadata["source"],
                "empirical_model_results": metadata["source"] == "model",
            }
            write_json(directory / "config.json", config)
            write_json(directory / "scenarios.json", selected)
        manifest.update(status="running", completed_at=None)
        write_json(manifest_path, manifest)
        by_trial = {row["trial_id"]: row for row in selected}
        expected_ids = set(by_trial)
        existing = load_responses(directory)
        if len({r["trial_id"] for r in existing}) != len(existing):
            raise ValueError("Duplicate stored trial records")
        if any(
            r["trial_id"] not in expected_ids
            or r["fingerprint"] != fingerprint
            or r["source"] != metadata["source"]
            or r["status"] not in ("completed", "failed")
            for r in existing
        ):
            raise ValueError("Stored responses do not match this run")
        for record in existing:
            expected_path = directory / "responses" / f"{digest(record['trial_id'])}.json"
            if not expected_path.exists():
                raise ValueError("Stored response filename does not match its trial")
            if record["status"] == "completed":
                if task == "decision":
                    OptionScores(**record["scores"])
                else:
                    option_count = len(by_trial[record["trial_id"]]["visible"]["options"])
                    check_choice_scores(record["scores"], option_count)
        session_started = datetime.now(UTC).isoformat()
        latencies: list[float] = []
        first_trial_resources: dict[str, Any] | None = None
        reset_peak = getattr(adapter, "reset_peak_memory", None)
        if reset_peak is not None:
            reset_peak()
        for row in selected:
            path = directory / "responses" / f"{digest(row['trial_id'])}.json"
            previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
            if previous is not None and (previous["status"] == "completed" or not retry_failed):
                continue
            record: dict[str, Any] = {
                "trial_id": row["trial_id"],
                "fingerprint": fingerprint,
                "source": metadata["source"],
                "previous_attempts": []
                if previous is None
                else previous["previous_attempts"]
                + [{k: v for k, v in previous.items() if k != "previous_attempts"}],
            }
            started = time.perf_counter()
            try:
                # Only visible prompt and choice strings are passed to the adapter.
                prompt, options = row["visible"]["prompt"], row["visible"]["options"]
                if task == "decision":
                    scores = asdict(adapter.score_options(prompt, options))
                else:
                    scores = {"log_probs": adapter.score_choices(prompt, options)}
                record.update(status="completed", scores=scores)
            except Exception as error:
                record.update(status="failed", error=str(error), error_type=type(error).__name__)
            latencies.append(time.perf_counter() - started)
            if first_trial_resources is None:
                first_trial_resources = resource_usage(adapter)
            write_json(path, record)
        records = load_responses(directory)
        completed = sum(record["status"] == "completed" for record in records)
        manifest["sessions"] = manifest.get("sessions", []) + [
            {
                "started_at": session_started,
                "finished_at": datetime.now(UTC).isoformat(),
                "resumed": resume,
                "scored_trials": len(latencies),
                "timing": timing_summary(latencies),
                "first_trial_resources": first_trial_resources,
                "session_resources": resource_usage(adapter),
            }
        ]
        manifest.update(
            status="completed" if completed == len(selected) else "completed_with_failures",
            completed_trials=completed,
            failed_trials=len(records) - completed,
            selected_trials=len(selected),
            completed_at=datetime.now(UTC).isoformat(),
        )
        write_json(manifest_path, manifest)
        return manifest
    except Exception as error:
        # Do not rewrite an existing manifest after rejecting a mismatched resume.
        if manifest_path.exists():
            current = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (
                current.get("fingerprint") == fingerprint
                and digest(current.get("config")) == fingerprint
                and current.get("source") == metadata["source"]
            ):
                current.update(status="failed", error=str(error), error_type=type(error).__name__)
                write_json(manifest_path, current)
        raise
    finally:
        lock.unlink(missing_ok=True)
