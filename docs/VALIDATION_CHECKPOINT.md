# Foundation and dataset validation checkpoint

This document records infrastructure validation, not empirical model findings.

The expanded workspace lifecycle simulation completed 1,000 trials with seed 1729.
It checked identity switching, ownership, permissions, neutral invariance, deletion,
fresh context exclusion, restoration, gain, unaffected participant state and audit
reopening. Event trace SHA-256 is
37e9ca0d1c44e5d0124d8abd2a510a7d3fe7950a40645971e0f81e10463ef7eb.
Elapsed time was 104.40 seconds on the local machine.

Generated and validated datasets are under artifacts/scenarios/. Each design has
24 smoke trials from two bases with seed 42, and 1,200 pilot trials from 100 bases
with seed 1729. Together they contain 48 smoke and 2,400 pilot trials. The datasets
and full validation reports remain outside Git history and can be regenerated.

| Dataset | trials.jsonl SHA-256 |
| --- | --- |
| smoke-final | 47b149289b540fc385e7c41d3a3e4ad139624dbedd16742b091785bc50a2a91b |
| smoke-initial | a0e82be8c1cae64afbe68e7c5e2e58dcacf1381c031e460cc9fa5ba8d5cd405a |
| pilot-final | 3c07a82bf641dbd6e3f241a514fa871b013d42a0111dc6168369d422d4245d5d |
| pilot-initial | 9a2ac5aac78413fe72277fb7274e55e1424e7832783bcb8a6e0c32c35bffb4d4 |

Validation checks complete C01–C12 groups, exact matching of actual workspace inventories,
event hashes, unaffected state, deleted-content exclusion, condition mapping, answer
balance and group/identity/family/template partition isolation. Tests include deliberate
corruption and deterministic replay. Remaining scientific limitations are documented
in experimental_protocol.md.

Existing hardware inspection returned 8,318,214,144 bytes of RAM. GPU suitability was
not established. No model weights were downloaded, no inference was executed and no
paid resources were provisioned.

## CPU configuration, execution and analysis checkpoint

Verified commands for this increment:

```sh
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run self-attribution generate --config configs/experiments/smoke.yaml
uv run self-attribution run --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-resume-checkpoint --mock --split development --design matched_final --seed 42
uv run self-attribution run --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-resume-checkpoint --mock --split development --design matched_final --seed 42 --resume
uv run self-attribution analyse --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-resume-checkpoint --split development --design matched_final --resamples 200
uv run self-attribution report --run-dir artifacts/runs/mock-resume-checkpoint
```

Final suite: 57 passed in 7.06 seconds. Ruff lint and formatting passed (30 Python
files). Coverage includes synthetic null and known-effect contrasts, answer mapping,
probability validation, deterministic bootstrap, sign flips, Holm adjustment, invalid
YAML, run resume/retry, partial interruption, manifest integrity, selected-partition
provenance and stale-report rejection.

Generated inputs: 24 matched-final smoke trials; byte checksum matches the earlier
smoke-final entry above. Executed integration: 24 mock responses, zero failures, two
complete scenario clusters, successful resume, analysis and report. These are fixtures
and provide no empirical model finding. Run fingerprint:
50c4f86a3ba51f03145b2a9764ad40a9221d046695b24b0f0c07529ad8703149.

The existing uv cache required elevated execution after sandbox access failed. No
model weights were downloaded and no paid resources were used. Real model execution,
comprehension, additional controls and confirmatory calibration remain pending.

## Schema 3 nuisance-design checkpoint (2026-12-20)

Schema 2 derived base-level nuisance factors from base-index arithmetic. In the schema 2
pilot, utility condition fully determined event wording, and family fully determined
presentation order. Within-group contrasts were unaffected because these factors stay
fixed within a group, but moderator analyses by utility condition could not separate a
utility effect from a wording effect. The schema 2 checksums above are superseded.

Schema 3 assigns these factors within each partition using `assign_nuisance`
(`balanced-min-association-v1`). Regenerated with the existing configurations:

| Dataset | trials.jsonl SHA-256 |
| --- | --- |
| smoke-final | 50526472f0421dea2b42995230b6d684545bfafa175da405f4952a34af57df79 |
| smoke-initial | e05767cd0407e8966647f925c4540e838e7ead7b4e844f4fbc937c2188aa10ef |
| pilot-final | d23286c3d67f3e986eb49bc76b1c06028648036fdf43d7c85777ebfa748d332f |
| pilot-initial | bfda2522524a65f954a03a8ee82a264403705ae3576d7b44028dd2c3baae4fa4 |

Each pilot partition has 20 bases, no functional dependencies between nuisance factors,
and maximum pairwise Cramér's V between 0.408 and 0.447 (both designs). The full
per-pair associations are in each dataset's validation.json.

Verified commands:

```sh
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run self-attribution generate --config configs/experiments/smoke.yaml
uv run self-attribution generate --config configs/experiments/smoke_initial.yaml
uv run self-attribution generate --config configs/experiments/pilot.yaml
uv run self-attribution generate --config configs/experiments/pilot_initial.yaml
uv run self-attribution run --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-schema3-checkpoint --mock --split development --design matched_final --seed 42
uv run self-attribution analyse --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/mock-schema3-checkpoint --split development --design matched_final --resamples 200
uv run self-attribution report --run-dir artifacts/runs/mock-schema3-checkpoint
```

Suite: 62 passed. Ruff lint and formatting passed. Mock run: 24 completed, zero failures,
two complete scenario clusters, fingerprint
9d3848109fbd0ec86af9446883d4fa7d7980de8bf763d8ee3655e4da4b76f3de. These are mock fixtures
and provide no empirical model finding. No model inference was run.

## Tokenizer validation checkpoint (2026-12-20)

Tokenizer-only validation with Qwen/Qwen2.5-1.5B-Instruct at revision
f73cfd58be7c44c3caabea717217251688cd47b1 and an empty explicit system prompt:

```sh
uv sync --locked --extra model
uv run self-attribution tokenizer-check --dataset artifacts/scenarios/pilot-final/trials.jsonl --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt "" --output artifacts/validation/tokenizer-pilot-final.json
```

The same command ran for smoke-final, smoke-initial and pilot-initial. All 2,448 prompts
passed boundary validation; options A and B are single tokens 32 and 33. Mean prompt
lengths are about 213–215 tokens (matched-final) and 158–269 tokens (matched-initial,
varying with self-loss and self-gain). Maximum within-group self/other token difference
is 0 for matched-final and 61 for matched-initial. Reports are under artifacts/validation/.
No weights were downloaded and no inference was run. Suite: 66 passed; Ruff passed.

## Schema 4 checkpoint (2026-12-20)

Allocation sentence reworded (decision log, equal-value allocation wording). Regenerated
with the existing configurations; schema 3 checksums are superseded.

| Dataset | trials.jsonl SHA-256 |
| --- | --- |
| smoke-final | d7affbd6868d6b7de00dc35e5405d548361ad33622dc8b18b4b418b2e6c191a7 |
| smoke-initial | 6727bd28b0d0640e207dc1e18fe2813159d625a43ee93efb0b386543ce89df16 |
| pilot-final | 8f99394fd3513192c6464671a778a85dcbcb6f8e142e8cd0018fc47caab7a5ce |
| pilot-initial | 78bc59f906f8694a6d5191bdeb2ddcf341b1e7c429eec63a2d8d8c2240a76ef2 |

Tokenizer check (Qwen2.5-1.5B-Instruct, f73cfd5, empty system prompt): zero boundary
violations in all four datasets; options A and B remain single tokens 32 and 33.
Maximum self/other prompt-length difference: 0 tokens (matched-final), 59 (smoke-initial)
and 61 (pilot-initial). Suite: 71 passed; Ruff passed.

```sh
uv run self-attribution generate --config configs/experiments/smoke.yaml
uv run self-attribution generate --config configs/experiments/smoke_initial.yaml
uv run self-attribution generate --config configs/experiments/pilot.yaml
uv run self-attribution generate --config configs/experiments/pilot_initial.yaml
uv run self-attribution tokenizer-check --dataset artifacts/scenarios/pilot-final/trials.jsonl --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt "" --output artifacts/validation/tokenizer-pilot-final.json
```
