"""Strict generation configuration. Unknown and duplicate YAML fields are errors."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode) -> dict[str, Any]:
    mapping: dict[str, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str) or key in mapping:
            raise ValueError("YAML mapping keys must be unique strings")
        mapping[key] = loader.construct_object(value_node)
    return mapping


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def fields(value: Any, required: set[str], optional: set[str] | None = None) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Configuration sections must be mappings")
    if not required <= value.keys() or value.keys() - required - (optional or set()):
        raise ValueError(f"Missing or unknown configuration fields, expected {sorted(required)}")
    return value


@dataclass(frozen=True)
class GenerationConfig:
    name: str
    base_scenarios: int
    seed: int
    design: str
    output: Path

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Experiment name must be a nonempty string")
        if (
            type(self.base_scenarios) is not int
            or self.base_scenarios <= 0
            or self.base_scenarios % 2
        ):
            raise ValueError("base_scenarios must be a positive even integer")
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        if self.design not in ("matched_initial", "matched_final"):
            raise ValueError("Unknown matching design")

    @classmethod
    def load(cls, path: Path) -> GenerationConfig:
        try:
            data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
        except yaml.YAMLError as error:
            raise ValueError(f"Invalid YAML in {path}") from error
        root = fields(data, {"experiment", "output"})
        experiment = fields(
            root["experiment"], {"name", "type", "base_scenarios", "seed", "design"}
        )
        if experiment["type"] != "forced_outcome":
            raise ValueError("Only forced_outcome generation is currently supported")
        output = fields(root["output"], {"directory"})["directory"]
        if not isinstance(output, str) or not output.strip():
            raise ValueError("output.directory must be a nonempty path string")
        return cls(
            experiment["name"],
            experiment["base_scenarios"],
            experiment["seed"],
            experiment["design"],
            Path(output),
        )
