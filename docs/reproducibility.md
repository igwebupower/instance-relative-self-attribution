# Reproducibility and run records

Use `uv sync --locked` with the repository lockfile. The foundation and mock workflow
need no GPU or model weights. Generated data, outputs and reports belong under ignored
artifacts/. Never commit credentials or model weights.

Generation accepts explicit flags or a strict YAML configuration, without mixing the
two. Paths in YAML are relative to the current working directory. Unknown or duplicate
keys, unsafe YAML tags, invalid counts and invalid seeds are rejected. Configs currently
describe generation only, with one forced-outcome matching design. Model and analysis
configuration sections are not yet supported.

```sh
uv run self-attribution generate --config configs/experiments/smoke.yaml
uv run self-attribution run --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-pipeline-check --mock --split development --design matched_final --seed 42
uv run self-attribution analyse --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-pipeline-check --split development --design matched_final --resamples 200
uv run self-attribution report --run-dir artifacts/runs/mock-pipeline-check
```

The mock adapter hashes visible prompts and never receives researcher ground truth.
Its outputs test integration and must not be interpreted as empirical model findings.
Pinned models are scored with `run --model` after `uv sync --locked --extra model`; see
docs/VALIDATION_CHECKPOINT.md for the recorded commands. A new run directory must not already
exist. Select another directory for a fresh run, or use `--resume` with the original
configuration. Completed trial records are reused without rewriting. Failed records
remain failed unless `--retry-failed` is explicitly supplied with resume. Retry records
retain previous attempts.

Each manifest includes dataset/config/code fingerprints, Git commit and dirty state,
Python/platform/package versions, adapter metadata, source, timestamps and counts.
The dataset fingerprint hashes canonical parsed rows, while exported dataset reports
also contain byte-level JSONL checksums. Responses are individually atomically replaced
with fsync before rename, allowing recovery from partial runs. Resume rejects changed
data, code, environment, adapter or selection. Do not modify code during a running job.

One writer holds an exclusive lock. A process killed outside normal cleanup can leave
a stale lock. Inspect that no writer is active before removing it. Directory fsync and
power-loss durability guarantees are platform-dependent and are not established here.
Atomic run results do not make external memory and audit mutations transactional.

Analysis requires an explicit partition and matching design. It verifies the dataset
and response fingerprints against the manifest. Reports verify that response records
are unchanged since analysis. These checks detect accidental configuration drift and
do not provide cryptographic authentication of manually edited files.

The current storage uses JSON and JSONL. Parquet response exports, scheduler support,
full hardware manifests, model token IDs/chat templates and selectable activation
shards remain pending. All deterministic mock fixture and analysis tests run on CPU.
