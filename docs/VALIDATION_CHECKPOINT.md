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

## Colab GPU pipeline check (2026-12-20)

Executed on the free Colab tier (Tesla T4, 15,360 MiB) from the repository bundle at
50040c5. The jacobian-lens environment needed `uv sync --locked --extra dev` because
`datasets` is only in its dev extra. The first fit failed for this reason, and the
notebook was fixed in dc21688. The fix was applied by hand in the live session. Commands
(run inside the notebook with `MODEL`, `REVISION`, `TAG=qwen2.5-1.5b-instruct-colab` and
`PURPOSE=pipeline_check`):

```sh
uv run self-attribution generate --config configs/experiments/smoke.yaml
uv run self-attribution export-lens-inputs --dataset artifacts/scenarios/smoke-final/trials.jsonl --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt '' --split development --design matched_final --output artifacts/lens/smoke-final-qwen2.5-1.5b-instruct-colab
(cd ../Jacobian/jacobian-lens && uv sync --locked --extra dev)
uv run --project ../Jacobian/jacobian-lens python scripts/jlens_bridge.py fit --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --dtype float32 --device cuda --prompts 8 --max-seq-len 128 --dim-batch 16 --purpose pipeline_check --output artifacts/lens/qwen2.5-1.5b-instruct-colab-pipeline_check/lens.pt
uv run --project ../Jacobian/jacobian-lens python scripts/jlens_bridge.py apply --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --dtype float32 --device cuda --lens artifacts/lens/qwen2.5-1.5b-instruct-colab-pipeline_check/lens.pt --inputs artifacts/lens/smoke-final-qwen2.5-1.5b-instruct-colab/lens_inputs.jsonl --output artifacts/lens/smoke-final-qwen2.5-1.5b-instruct-colab/readout-pipeline_check.jsonl
uv run self-attribution run --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir artifacts/runs/smoke-qwen2.5-1.5b-instruct-colab --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt '' --dtype float32 --device cuda --split development --design matched_final --seed 42 --resume
```

Verified locally after transfer: the smoke-final checksum matches the schema 4 value. The
lens SHA-256 (8c34da07...f890c) and readout SHA-256 (2d4d9d86...4e853) match their
manifests. Outputs are under artifacts/lens/ and artifacts/runs/smoke-qwen2.5-1.5b-instruct-colab/.

- Lens fit (`pipeline_check`, 8 WikiText prompts, unpinned corpus revision): 27 source
  layers, 1,343 s (about 168 s per prompt), peak CUDA allocation 14,762,321,408 bytes
  (13.75 GiB, about 92% of the T4). The first prompt logs `max_d_mean=nan` by design
  (jlens/fitting.py sets it to nan when no running mean exists). It then fell from 0.58
  to 0.14 over prompts 2–8 and had not converged, as expected for 8 prompts.
- Lens apply: 24 records, 27 layers, top-k 10, 26.4 s, peak CUDA 6,256,522,240 bytes.
- Smoke scoring: 24/24 trials completed, 0 failed, one response per unique trial ID, all
  fingerprints match the manifest, all scores finite (torch 2.15.0+cu132, float32, empty
  system prompt). P(A)+P(B) ranged from 0.883 to 0.928 (median 0.909). The run was
  started by an earlier cell and finished with `--resume`, so its wall-clock interval
  (15:51–16:23 UTC) includes idle time and is not a throughput measurement. Peak memory
  for a single scoring inference was not recorded.

These are pipeline and plumbing checks on the development split. The lens is labelled
`pipeline_check` and cannot support findings. No analysis or contrasts were run, and no
empirical conclusions are drawn.

## Comprehension item validation (2026-12-20)

Tokenizer-only validation of comprehension items (Qwen2.5-1.5B-Instruct, f73cfd5, empty
system prompt): 13,200 pilot-final and 12,600 pilot-initial items, zero boundary
violations, and option letters A–E are single tokens 32–36. Report:
artifacts/validation/comprehension-tokenizer-pilot-final.json. After the `render` split,
regenerating smoke-final reproduced checksum d7affbd6...6c191a7. Mock end-to-end check:
264 smoke-final items scored, 0 failed, 0 environment access violations. No model scored
any comprehension item.

```sh
uv run self-attribution tokenizer-check --task comprehension --dataset artifacts/scenarios/pilot-final/trials.jsonl --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt "" --output artifacts/validation/comprehension-tokenizer-pilot-final.json
uv run self-attribution run --task comprehension --mock --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir <scratch> --split development --design matched_final
uv run self-attribution comprehension-summary --dataset artifacts/scenarios/smoke-final/trials.jsonl --run-dir <scratch> --split development --design matched_final
```
