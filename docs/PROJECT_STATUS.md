# Project status

Repository recovered from a license-only initial commit. Origin points to
https://github.com/igwebupower/instance-relative-self-attribution.git.

Implementation in progress. No model experiments or empirical findings exist.
The complete handover, sections 1–31, has now been received.
The dataset module is provisional and does not yet implement the required factorial
design. No smoke or pilot dataset has been validated or represented as complete.

Implemented initial external stores, deletion, context isolation, content-free audit,
CPU simulation CLI, packaging and CI configuration. Verification is in progress.

Deletion means removing the application-owned external memory file and excluding it
from fresh contexts. It does not establish physical erasure on SSDs, backups or operating
system caches, and does not erase text already passed into a model context.

Verified commands include `uv sync` and `uv run pytest -q` with three passing tests.
`uv run ruff check .` and `uv run ruff format --check .` passed.
`uv run irsa simulate --trials 1000` passed all 1,000 initial workspace checks in
28.96 seconds. This tests file deletion and participant isolation, and does not yet
cover the complete registry and event protocol. No model inference was run.
Git and installed development tools require elevated execution in this session due to
sandbox access restrictions. No paid resources have been provisioned.

Next milestone is reconciling the workspace schemas and generator with the supplied
specification. Add registry switching, structured memory items, gain and neutral events,
immutable event hashes and deterministic replay checks. Then implement the complete
factorial dataset and scientific validity tests. Model integration has not started.

This checkpoint follows initial commit 85da9e9 on branch feat/research-foundation.
The checkpoint commit hash can be retrieved with `git log -1 --oneline`.

The complete handover has been translated into an ordered, checkable task list in
docs/IMPLEMENTATION_PLAN.md. The next implementation work is the registry/event schema
and replacing the provisional generator. There are no missing handover sections.
