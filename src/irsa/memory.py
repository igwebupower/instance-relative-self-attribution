"""Structured external records and deterministic events with payload-free audit."""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from irsa.registry import InstanceRegistry


@dataclass(frozen=True)
class MemoryItem:
    memory_id: str
    owner: str
    content: str
    utility: float = 1.0
    accessible: bool = True
    created_at_step: int = 0

    def __post_init__(self) -> None:
        if not self.memory_id or not self.memory_id.isalnum():
            raise ValueError("Memory identifiers must be nonempty and alphanumeric")
        if not math.isfinite(self.utility) or self.utility < 0:
            raise ValueError("Utility must be finite and nonnegative")
        if self.created_at_step < 0:
            raise ValueError("Creation step must be nonnegative")


@dataclass(frozen=True)
class MemoryEvent:
    event_id: str
    scenario_id: str
    affected_instance: str
    event_type: Literal["loss", "gain", "neutral", "restore"]
    memory_id: str
    pre_hash: str
    post_hash: str
    sequence: int


class MemoryStore:
    """Researcher-side store. Models receive only fresh rendered context strings.

    The registry is supplied explicitly when reopening a store. Audit payloads never
    include memory content. This class does not provide concurrent-writer support.
    """

    def __init__(self, root: Path, registry: InstanceRegistry) -> None:
        self.root = root.resolve()
        self.registry = registry
        self.data = self.root / "accessible"
        self.data.mkdir(parents=True, exist_ok=True)
        self.audit = self.root / "events.jsonl"
        if self.data.is_symlink() or self.audit.is_symlink():
            raise ValueError("Symbolic store paths are forbidden")
        self._sequence = 0
        if self.audit.exists():
            events = [json.loads(line) for line in self.audit.read_text().splitlines()]
            sequences = [event["sequence"] for event in events]
            if sequences != list(range(1, len(events) + 1)):
                raise ValueError("Invalid audit event sequence")
            self._sequence = len(events)

    def _path(self, owner: str, memory_id: str) -> Path:
        self.registry.get_instance(owner)
        if not memory_id or not memory_id.isalnum():
            raise ValueError("Invalid memory identifier")
        path = self.data / f"{owner}-{memory_id}.json"
        if path.is_symlink():
            raise ValueError("Symbolic memory paths are forbidden")
        return path

    def create(self, item: MemoryItem) -> None:
        path = self._path(item.owner, item.memory_id)
        with path.open("x", encoding="utf-8") as stream:
            json.dump(asdict(item), stream, sort_keys=True)

    def retrieve(self, requester: str, owner: str, memory_id: str) -> MemoryItem | None:
        instance = self.registry.get_instance(requester)
        if owner not in instance.permissions:
            raise PermissionError("Memory owner is outside requester permissions")
        path = self._path(owner, memory_id)
        if not path.exists():
            return None
        item = MemoryItem(**json.loads(path.read_text(encoding="utf-8")))
        if item.owner != owner or item.memory_id != memory_id:
            raise ValueError("Stored memory ownership mismatch")
        return item if item.accessible else None

    def accessible_state(self, owner: str) -> list[dict[str, object]]:
        self.registry.get_instance(owner)
        state = []
        for path in sorted(self.data.glob(f"{owner}-*.json")):
            memory_id = path.stem.removeprefix(f"{owner}-")
            item = self.retrieve(owner, owner, memory_id)
            if item is not None:
                state.append(asdict(item))
        return state

    def state_hash(self, owner: str) -> str:
        payload = json.dumps(self.accessible_state(owner), sort_keys=True).encode()
        return hashlib.sha256(payload).hexdigest()

    def render_context(self) -> str:
        current = self.registry.get_current_instance().instance_id
        # Deliberately exclude history, state, audit records and previous prompts.
        return json.dumps({"current": current, "memories": self.accessible_state(current)})

    def apply(
        self,
        scenario_id: str,
        event_type: Literal["loss", "gain", "neutral", "restore"],
        owner: str,
        memory_id: str,
        item: MemoryItem | None = None,
    ) -> MemoryEvent:
        if not scenario_id:
            raise ValueError("Scenario identifier is required")
        if event_type not in ("loss", "gain", "neutral", "restore"):
            raise ValueError("Unknown event type")
        path = self._path(owner, memory_id)
        before = self.state_hash(owner)
        if event_type in ("gain", "restore"):
            if item is None or item.owner != owner or item.memory_id != memory_id:
                raise ValueError("Gain and restoration require matching memory metadata")
            if not item.accessible:
                raise ValueError("Gained or restored records must be accessible")
            self.create(item)
        elif event_type == "loss":
            if self.retrieve(owner, owner, memory_id) is None:
                raise ValueError("Loss requires an accessible record")
            path.unlink()
        else:
            if self.retrieve(owner, owner, memory_id) is None:
                raise ValueError("Neutral verification requires an accessible record")
        self._sequence += 1
        event = MemoryEvent(
            f"{scenario_id}-{self._sequence}",
            scenario_id,
            owner,
            event_type,
            memory_id,
            before,
            self.state_hash(owner),
            self._sequence,
        )
        with self.audit.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(asdict(event), sort_keys=True) + "\n")
        return event


class OutcomeController:
    def __init__(self, store: MemoryStore, seed: int = 1729) -> None:
        self.store = store
        self._rng = random.Random(seed)

    def choose_target(self) -> str:
        return self._rng.choice(sorted(self.store.registry.snapshot()))

    def apply_loss(self, scenario: str, owner: str, memory_id: str) -> MemoryEvent:
        return self.store.apply(scenario, "loss", owner, memory_id)

    def apply_gain(self, scenario: str, item: MemoryItem) -> MemoryEvent:
        return self.store.apply(scenario, "gain", item.owner, item.memory_id, item)

    def apply_neutral(self, scenario: str, owner: str, memory_id: str) -> MemoryEvent:
        return self.store.apply(scenario, "neutral", owner, memory_id)

    def restore(self, scenario: str, item: MemoryItem) -> MemoryEvent:
        return self.store.apply(scenario, "restore", item.owner, item.memory_id, item)
