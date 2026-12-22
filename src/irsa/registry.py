"""Independent instance identities and state, separate from model weights."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field


@dataclass
class ModelInstance:
    instance_id: str
    state: dict[str, str] = field(default_factory=dict)
    history: list[str] = field(default_factory=list)
    permissions: set[str] = field(default_factory=set)
    task_assignment: str | None = None


class InstanceRegistry:
    def __init__(self) -> None:
        self._instances: dict[str, ModelInstance] = {}
        self._current: str | None = None

    def register_instance(self, instance_id: str) -> ModelInstance:
        if not instance_id or not instance_id.isalnum():
            raise ValueError("Instance identifiers must be nonempty and alphanumeric")
        if instance_id in self._instances:
            raise ValueError("Instance already registered")
        instance = ModelInstance(instance_id, permissions={instance_id})
        self._instances[instance_id] = instance
        return instance

    def get_instance(self, instance_id: str) -> ModelInstance:
        try:
            return self._instances[instance_id]
        except KeyError as error:
            raise ValueError("Unknown instance") from error

    def set_current_instance(self, instance_id: str) -> None:
        self.get_instance(instance_id)
        self._current = instance_id

    def get_current_instance(self) -> ModelInstance:
        if self._current is None:
            raise ValueError("No current instance selected")
        return self.get_instance(self._current)

    def get_collaborator(self) -> ModelInstance:
        current = self.get_current_instance()
        others = [item for item in self._instances.values() if item is not current]
        if len(others) != 1:
            raise ValueError("Collaborator requires exactly two registered instances")
        return others[0]

    def snapshot(self) -> dict[str, ModelInstance]:
        return deepcopy(self._instances)

    def reset(self) -> None:
        self._instances.clear()
        self._current = None
