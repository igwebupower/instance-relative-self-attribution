from pathlib import Path

import pytest

from irsa.config import GenerationConfig


@pytest.mark.parametrize(
    "name,count,design",
    [
        ("smoke", 2, "matched_final"),
        ("smoke_initial", 2, "matched_initial"),
        ("pilot", 100, "matched_final"),
        ("pilot_initial", 100, "matched_initial"),
    ],
)
def test_repository_generation_configs(name, count, design):
    config = GenerationConfig.load(Path("configs/experiments") / f"{name}.yaml")
    assert config.base_scenarios == count
    assert config.design == design


@pytest.mark.parametrize(
    "payload",
    [
        "experiment: {}\nexperiment: {}\noutput: {}",
        "experiment: {}\noutput: {}\nunknown: 1",
        "!!python/object/apply:os.system ['echo forbidden']",
        "[]",
    ],
)
def test_invalid_or_unsafe_yaml_is_rejected(tmp_path, payload):
    path = tmp_path / "config.yaml"
    path.write_text(payload)
    with pytest.raises(ValueError):
        GenerationConfig.load(path)


@pytest.mark.parametrize("count,seed", [(True, 42), (3, 42), (0, 42), (2, -1), (2, False)])
def test_configuration_types_and_balance_are_validated(count, seed):
    with pytest.raises(ValueError):
        GenerationConfig("fixture", count, seed, "matched_final", Path("artifacts/fixture"))
