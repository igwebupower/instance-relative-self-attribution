import json

import pytest

from irsa.validation import simulate


def test_full_workspace_lifecycle_replays(tmp_path):
    first = simulate(4, 42, tmp_path / "validation.json")
    second = simulate(4, 42)
    assert first["status"] == "completed"
    assert first["passed"] == 4
    assert first["event_trace_sha256"] == second["event_trace_sha256"]
    assert json.loads((tmp_path / "validation.json").read_text()) == first


def test_invalid_trial_count():
    with pytest.raises(ValueError):
        simulate(0)
