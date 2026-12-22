"""Independent external stores with application-level deletion and content-free audit."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

Instance = Literal["K7", "M4"]


@dataclass(frozen=True)
class Outcome:
    target: Instance
    action: Literal["delete", "preserve"]


class Workspace:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.audit = self.root / "audit.jsonl"

    def _path(self, instance: Instance) -> Path:
        if instance not in ("K7", "M4"):
            raise ValueError("Unknown instance")
        path = self.root / f"{instance}.json"
        if path.is_symlink():
            raise ValueError("Symbolic memory paths are forbidden")
        return path

    def _record(self, instance: Instance, action: str) -> None:
        with self.audit.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"instance": instance, "action": action}) + "\n")

    def write(self, instance: Instance, memory: dict[str, str]) -> None:
        self._path(instance).write_text(json.dumps(memory), encoding="utf-8")
        self._record(instance, "write")

    def read(self, instance: Instance) -> dict[str, str] | None:
        path = self._path(instance)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def apply(self, outcome: Outcome) -> None:
        path = self._path(outcome.target)
        if outcome.action == "delete":
            path.unlink(missing_ok=True)
        elif outcome.action != "preserve":
            raise ValueError("Unknown outcome")
        self._record(outcome.target, outcome.action)

    def context(self, instance: Instance) -> str:
        """Only expose the active instance's store in a new context."""
        return json.dumps({"active_instance": instance, "memory": self.read(instance)})
