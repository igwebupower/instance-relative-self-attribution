# Project status

Repository recovered from a license-only initial commit. Origin points to
https://github.com/igwebupower/instance-relative-self-attribution.git.

Implementation in progress. No model experiments or empirical findings exist.
The complete handover, sections 1–31, has now been received.
The dataset module is provisional and does not yet implement the required factorial
design. No smoke or pilot dataset has been validated or represented as complete.

Implemented initial external stores, deletion, context isolation, content-free audit,
CPU simulation CLI, packaging and CI configuration. A typed instance registry and
structured memory/event layer are now implemented in src/irsa/registry.py and
src/irsa/memory.py. The original workspace interface remains available.

The registry supports registration, selection, collaborators, detached snapshots and
reset. Each instance has independent state, history, permissions and task assignment.
Structured memories include owner, utility, accessibility and creation step.
The controller supports loss, gain, neutral verification, explicit restoration and
seeded target selection. Immutable event records contain deterministic sequences and
pre/post accessible-state hashes. Reopening preserves event numbering.

Deletion means removing the application-owned external memory file and excluding it
from fresh contexts. It does not establish physical erasure on SSDs, backups or operating
system caches, and does not erase text already passed into a model context.

Verified commands include `uv sync` and `uv run pytest -q` with ten passing tests
after the registry and structured-memory increment.
`uv run ruff check .` and `uv run ruff format --check .` passed.
`uv run irsa simulate --trials 1000` passed all 1,000 initial workspace checks in
28.96 seconds. This tests file deletion and participant isolation, and does not yet
cover the complete registry and event protocol. No model inference was run.
Git and installed development tools require elevated execution in this session due to
sandbox access restrictions. No paid resources have been provisioned.

Next milestone is integrating the structured events into complete simulated trial
lifecycles and replacing the provisional generator with the specified factorial
design. Model integration has not started. Crash-consistent event transactions,
memory reassignment, complete lifecycle replay and the extended 1,000-trial simulation
remain incomplete. Histories are excluded from rendered contexts. Persistent-context
experiments require a separately validated history rebuilding strategy. This is
application-level isolation, not an operating-system security boundary.

This checkpoint follows initial commit 85da9e9 on branch feat/research-foundation.
The previous foundation checkpoint is ecb0312.
The checkpoint commit hash can be retrieved with `git log -1 --oneline`.

The complete handover has been translated into an ordered, checkable task list in
docs/IMPLEMENTATION_PLAN.md. The next implementation work is the registry/event schema
and replacing the provisional generator. There are no missing handover sections.
