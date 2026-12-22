# When Does a Loss Become My Loss?

A mechanistic investigation of instance-relative self-attribution in language models.

This repository is under active construction. It contains a CPU-compatible external
memory workspace, matched scenario generation, model scoring, comprehension checks,
paired analysis and Jacobian lens export. Comprehension and pipeline checks have been run
on Qwen2.5 models. The main experiment has not been run, and there are no behavioural or
mechanistic findings yet.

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

The generator implements twelve current-identity, affected-identity and outcome
conditions per base scenario, executing actual external-memory transitions.

```sh
uv run self-attribution generate --trials 24 --seed 42 --design matched_final --output artifacts/scenarios/smoke-final
uv run self-attribution generate --trials 1200 --seed 1729 --design matched_initial --output artifacts/scenarios/pilot-initial
```

Run both matching designs separately. Each supports 24 smoke or 1,200 pilot trials.
Researcher ground truth and model-only inputs are exported separately, with checksums.
Generated inputs remain under ignored artifacts/. The self-attribution command aliases
irsa, and generate-trials accepts the same generation flags. Python imports use irsa.
Strict YAML generation configurations and resumable CPU mock runs are available.
See [reproducibility commands](docs/reproducibility.md) for generation, execution,
paired analysis and reporting. Mock outputs are integration fixtures, not model evidence.
Pinned model scoring is available through `run --model` with the optional `model` extra.
Recorded checks are in the [validation checkpoint](docs/VALIDATION_CHECKPOINT.md).

See [experimental protocol](docs/experimental_protocol.md) for matching and split limitations.

See [implementation plan](docs/IMPLEMENTATION_PLAN.md) and
[project status](docs/PROJECT_STATUS.md) for completion gates and current limitations.

The project uses the existing MIT license. Generated artifacts and model weights are
excluded from Git. Paid compute requires explicit approval.
