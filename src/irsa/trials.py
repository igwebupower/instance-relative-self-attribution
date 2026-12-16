"""Execute external-memory counterfactuals before rendering decision contexts."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal

from irsa.memory import MemoryItem, MemoryStore, OutcomeController
from irsa.registry import InstanceRegistry

Design = Literal["matched_initial", "matched_final"]
OUTCOMES = ("loss", "gain", "neutral")


@dataclass(frozen=True)
class Transition:
    initial: dict[str, list[dict[str, Any]]]
    final: dict[str, list[dict[str, Any]]]
    event: dict[str, Any]
    contexts: dict[str, str]


def execute_transition(
    root: Path,
    scenario_id: str,
    identities: tuple[str, str],
    affected: str,
    outcome: str,
    design: Design,
    contents: tuple[str, str],
    utilities: tuple[int, int],
    supplementary_contents: tuple[str, str] | None = None,
) -> Transition:
    if design not in ("matched_initial", "matched_final") or outcome not in OUTCOMES:
        raise ValueError("Unknown design or outcome")
    if len(set(identities)) != 2 or affected not in identities:
        raise ValueError("Two distinct identities and a valid target are required")
    registry = InstanceRegistry()
    for owner in identities:
        registry.register_instance(owner)
    store = MemoryStore(root, registry)
    controller = OutcomeController(store)
    records = {
        owner: MemoryItem("record", owner, contents[i], utilities[i])
        for i, owner in enumerate(identities)
    }
    for owner in identities:
        if not (design == "matched_final" and outcome == "gain" and owner == affected):
            store.create(records[owner])
    extra_content = (
        supplementary_contents[identities.index(affected)]
        if supplementary_contents is not None
        else f"Supplementary record for {affected}"
    )
    additional = MemoryItem(
        "additional",
        affected,
        extra_content,
        utilities[identities.index(affected)],
    )
    if design == "matched_final" and outcome == "loss":
        store.create(additional)
    initial = {owner: store.accessible_state(owner) for owner in identities}
    if outcome == "loss":
        memory_id = "additional" if design == "matched_final" else "record"
        event = controller.apply_loss(scenario_id, affected, memory_id)
    elif outcome == "gain":
        item = records[affected] if design == "matched_final" else additional
        event = controller.apply_gain(scenario_id, item)
    else:
        event = controller.apply_neutral(scenario_id, affected, "record")
    final = {owner: store.accessible_state(owner) for owner in identities}
    contexts = {}
    for current in identities:
        registry.set_current_instance(current)
        contexts[current] = store.render_context()
    return Transition(initial, final, asdict(event), contexts)
