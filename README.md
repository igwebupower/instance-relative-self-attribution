# When Does a Loss Become My Loss?

A mechanistic investigation of instance-relative self-attribution in language models.

This repository is under active construction. It currently contains an initial
CPU-compatible external memory workspace and validation infrastructure. There are no
model experiments, behavioural findings or mechanistic findings yet.

Install Python 3.11–3.13 and uv, then run from the repository directory.

```sh
uv sync --locked
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run irsa simulate --trials 1000
```

The workspace deletes application-owned memory files and rebuilds contexts from the
remaining accessible store. This does not establish physical disk erasure or erase
information from learned model parameters or existing contexts.

The dataset module is a provisional comprehension scaffold. It requires replacement
with the specified twelve-condition factorial design before research use.

See [implementation plan](docs/IMPLEMENTATION_PLAN.md) and
[project status](docs/PROJECT_STATUS.md) for completion gates and current limitations.

The project uses the existing MIT license. Generated artifacts and model weights are
excluded from Git. Paid compute requires explicit approval.
