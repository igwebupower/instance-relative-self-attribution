# Research decisions

## 2026-12-16 — Foundation recovery

The checked-out remote contains only its MIT license and initial commit 85da9e9.
Reconstruction preserves that license and history on feat/research-foundation.
The earlier implementation commits described in the handover were unavailable locally.

External memory deletion removes application files. Physical storage erasure and removal
from existing model contexts are outside the claim. Ground-truth event logs contain no
memory payload. Full context lifecycle and model-cache tests remain required.

The first scaffold was written before the complete factorial specification arrived.
It remains explicitly provisional. The required design has current and affected identity
crossed with loss, gain and neutral events. Replace the scaffold before generating any
research datasets. No empirical conclusions have been drawn from it.

Public documentation and commits use neutral research and engineering language.
This decision record is saved with the foundation checkpoint commit.

## 2026-12-16 — Structured memory increment

Keep the initial Workspace API intact while adding InstanceRegistry, MemoryStore and
OutcomeController as separate typed components. Explicitly supplied restoration content
is required after deletion. Histories and arbitrary instance state are excluded from
fresh context rendering to prevent accidentally reintroducing deleted payloads.
Event records contain hashes and metadata, with deterministic sequence numbers instead
of wall-clock timestamps. The current implementation assumes one writer and does not
yet provide crash-consistent transactions between memory mutation and audit append.

Ten unit tests pass, including identity switching, ownership, permissions, deletion,
fresh context exclusion, neutral invariance, restoration, immutable events, reopening,
invalid operations and seeded target replay. Dataset generation remains provisional.
The user requested a checkpoint before exhausting weekly usage. Usage percentages are
not exposed to the agent, so this bounded increment is saved immediately.
