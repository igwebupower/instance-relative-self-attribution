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
