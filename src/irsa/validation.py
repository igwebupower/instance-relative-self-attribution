"""Deterministic CPU-only workspace lifecycle validation."""

from __future__ import annotations

import hashlib
import json
import tempfile
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from irsa.memory import MemoryItem, MemoryStore, OutcomeController
from irsa.registry import InstanceRegistry


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def lifecycle(root: Path, trial: int, seed: int) -> list[dict[str, Any]]:
    registry = InstanceRegistry()
    for identity in ("K7", "M4"):
        registry.register_instance(identity)
    current, other = ("K7", "M4") if trial % 2 else ("M4", "K7")
    registry.set_current_instance(current)
    store = MemoryStore(root, registry)
    controller = OutcomeController(store, seed + trial)
    reference = OutcomeController(store, seed + trial)
    require(controller.choose_target() == reference.choose_target(), "Seeded assignment differs")
    item = MemoryItem("base", current, f"privatecanary{trial}", 3)
    collaborator = MemoryItem("base", other, f"collaborator{trial}", 1)
    store.create(item)
    store.create(collaborator)
    snapshot = registry.snapshot()
    registry.set_current_instance(other)
    require(registry.get_collaborator().instance_id == current, "Incorrect collaborator")
    require(registry.snapshot() == snapshot, "Switching altered instance state")
    try:
        store.retrieve(other, current, "base")
    except PermissionError:
        pass
    else:
        raise RuntimeError("Cross-instance access was permitted")
    registry.set_current_instance(current)
    registry.get_current_instance().history.append(item.content)
    before_other = store.state_hash(other)
    neutral = controller.apply_neutral(str(trial), current, "base")
    require(neutral.pre_hash == neutral.post_hash, "Neutral event changed state")
    loss = controller.apply_loss(str(trial), current, "base")
    require(loss.pre_hash != loss.post_hash, "Loss did not change state")
    require(store.retrieve(current, current, "base") is None, "Deleted memory remains retrievable")
    require(item.content not in store.render_context(), "Deleted content leaked through context")
    require(item.content not in store.audit.read_text(), "Audit contains deleted content")
    require(not (store.data / f"{current}-base.json").exists(), "Deleted file still exists")
    require(store.state_hash(other) == before_other, "Loss altered collaborator state")
    restored = controller.restore(str(trial), item)
    require(store.retrieve(current, current, "base") == item, "Explicit restoration failed")
    gained = controller.apply_gain(str(trial), MemoryItem("gain", current, f"gain{trial}"))
    require(gained.pre_hash != gained.post_hash, "Gain did not change state")
    reopened = MemoryStore(root, registry)
    require(reopened.retrieve(current, current, "base") == item, "Reopening changed ownership")
    require(reopened.state_hash(other) == before_other, "Other state changed after events")
    events = [asdict(event) for event in (neutral, loss, restored, gained)]
    require(
        [json.loads(line) for line in store.audit.read_text().splitlines()] == events,
        "Audit differs from executed events",
    )
    return events


def simulate(n: int, seed: int = 1729, output: Path | None = None) -> dict[str, Any]:
    if n <= 0:
        raise ValueError("Trial count must be positive")
    start = time.perf_counter()
    report: dict[str, Any] = {
        "trials": n,
        "seed": seed,
        "passed": 0,
        "status": "running",
        "model_experiments": 0,
    }
    checksums = hashlib.sha256()
    try:
        with tempfile.TemporaryDirectory(prefix="irsa-lifecycle-") as directory:
            for trial in range(n):
                events = lifecycle(Path(directory) / str(trial), trial, seed)
                checksums.update(json.dumps(events, sort_keys=True).encode())
                report["passed"] += 1
        report.update(status="completed", event_trace_sha256=checksums.hexdigest())
    except Exception as error:
        report.update(
            status="failed",
            failed_trial=report["passed"],
            error_type=type(error).__name__,
            error=str(error),
        )
        raise
    finally:
        report["seconds"] = time.perf_counter() - start
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
