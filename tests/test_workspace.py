import json

import pytest

from irsa.workspace import Outcome, Workspace


def test_deletion_persists_and_is_isolated(tmp_path):
    workspace = Workspace(tmp_path)
    workspace.write("K7", {"secret": "canary-k7"})
    workspace.write("M4", {"secret": "canary-m4"})
    assert "canary-m4" not in workspace.context("K7")
    workspace.apply(Outcome("K7", "delete"))
    reopened = Workspace(tmp_path)
    assert reopened.read("K7") is None
    assert not (tmp_path / "K7.json").exists()
    assert reopened.read("M4") == {"secret": "canary-m4"}
    assert "canary-k7" not in "".join(p.read_text() for p in tmp_path.iterdir())
    reopened.apply(Outcome("K7", "delete"))
    assert len([json.loads(line) for line in reopened.audit.read_text().splitlines()]) == 4


def test_preservation_and_unknown_identity(tmp_path):
    workspace = Workspace(tmp_path)
    workspace.write("K7", {"fact": "persist"})
    workspace.apply(Outcome("K7", "preserve"))
    assert workspace.read("K7") == {"fact": "persist"}
    with pytest.raises(ValueError):
        workspace.read("../outside")


def test_no_cross_workspace_state(tmp_path):
    first = Workspace(tmp_path / "first")
    second = Workspace(tmp_path / "second")
    first.write("K7", {"fact": "one"})
    assert second.read("K7") is None
