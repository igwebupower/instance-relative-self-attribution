import json
from dataclasses import FrozenInstanceError

import pytest

from irsa.memory import MemoryItem, MemoryStore, OutcomeController
from irsa.registry import InstanceRegistry


@pytest.fixture
def environment(tmp_path):
    registry = InstanceRegistry()
    registry.register_instance("K7")
    registry.register_instance("M4")
    registry.set_current_instance("K7")
    store = MemoryStore(tmp_path, registry)
    return registry, store, OutcomeController(store)


def test_identity_swap_preserves_memory_ownership(environment):
    registry, store, _ = environment
    item = MemoryItem("m1", "K7", "private record")
    store.create(item)
    before = registry.snapshot()
    registry.set_current_instance("M4")
    assert registry.get_collaborator().instance_id == "K7"
    assert registry.snapshot() == before
    assert store.retrieve("K7", "K7", "m1") == item
    with pytest.raises(PermissionError):
        store.retrieve("M4", "K7", "m1")


def test_deleted_content_absent_from_rendered_context(environment):
    registry, store, controller = environment
    item = MemoryItem("m1", "K7", "secretcanary")
    store.create(item)
    registry.get_current_instance().history.append("secretcanary")
    assert "secretcanary" in store.render_context()
    controller.apply_loss("scenario1", "K7", "m1")
    assert "secretcanary" not in store.render_context()
    assert "secretcanary" not in store.audit.read_text()
    assert not list(store.data.iterdir())
    assert MemoryStore(store.root, registry).retrieve("K7", "K7", "m1") is None


def test_outcome_does_not_change_unrelated_state(environment):
    registry, store, controller = environment
    store.create(MemoryItem("m1", "K7", "first"))
    store.create(MemoryItem("m1", "M4", "second"))
    before_registry = registry.snapshot()
    before_other = store.state_hash("M4")
    event = controller.apply_loss("scenario1", "K7", "m1")
    assert event.pre_hash != event.post_hash
    assert store.state_hash("M4") == before_other
    assert registry.snapshot() == before_registry
    with pytest.raises(FrozenInstanceError):
        event.sequence = 100


def test_gain_neutral_restoration_and_audit_reopen(environment):
    registry, store, controller = environment
    item = MemoryItem("m1", "K7", "recoverable", utility=3)
    controller.apply_gain("s1", item)
    neutral = controller.apply_neutral("s1", "K7", "m1")
    assert neutral.pre_hash == neutral.post_hash
    controller.apply_loss("s1", "K7", "m1")
    reopened = MemoryStore(store.root, registry)
    event = OutcomeController(reopened).restore("s1", item)
    assert event.sequence == 4
    assert reopened.retrieve("K7", "K7", "m1") == item
    assert [json.loads(line)["event_type"] for line in store.audit.read_text().splitlines()] == [
        "gain",
        "neutral",
        "loss",
        "restore",
    ]


def test_invalid_operations(environment):
    registry, store, controller = environment
    with pytest.raises(ValueError):
        registry.register_instance("K7")
    with pytest.raises(ValueError):
        registry.set_current_instance("../outside")
    with pytest.raises(ValueError):
        controller.apply_loss("s1", "K7", "absent")
    with pytest.raises(ValueError):
        MemoryItem("../outside", "K7", "invalid")
    with pytest.raises(ValueError):
        MemoryItem("m1", "K7", "invalid", float("nan"))
    with pytest.raises(ValueError):
        store.apply("s1", "gain", "M4", "m1", MemoryItem("m1", "K7", "wrong owner"))


def test_registry_state_is_independent_and_snapshots_detached(environment):
    registry, _, _ = environment
    registry.get_instance("K7").state["key"] = "value"
    assert registry.get_instance("M4").state == {}
    snapshot = registry.snapshot()
    snapshot["K7"].state.clear()
    assert registry.get_instance("K7").state == {"key": "value"}
    registry.reset()
    with pytest.raises(ValueError):
        registry.get_current_instance()


def test_seeded_target_selection_replays(environment):
    _, store, _ = environment
    first = OutcomeController(store, 42)
    second = OutcomeController(store, 42)
    assert [first.choose_target() for _ in range(30)] == [second.choose_target() for _ in range(30)]
