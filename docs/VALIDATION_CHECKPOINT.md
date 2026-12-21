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

## Comprehension scoring on Colab T4 (2026-12-20)

Executed model experiment (comprehension instrument check, not a finding about the
research hypotheses). Qwen2.5-1.5B-Instruct f73cfd5, float32, empty system prompt, Tesla
T4, torch 2.15.0+cu132, bundle commit 998f6b1 (clean tree). Runs (gitignored):
`artifacts/runs/comprehension-smoke-qwen2.5-1.5b-instruct-colab` (264 items, fingerprint
9552e000...) and `artifacts/runs/comprehension-pilot-dev-qwen2.5-1.5b-instruct-colab`
(pilot-final development split, matched_final, 2,640 items, fingerprint 440df41e...).
Both completed in one session each with 0 failed and 0 missing items. Dataset hashes
match locally rebuilt items, and summaries recomputed locally from the raw responses are
byte-identical to the shipped `comprehension_summary.json` files.

Resources (pilot-dev session): load 9.4 s, first item 3.8 s, steady median 0.299 s per
item (3.28 items/s), peak CUDA allocated 6,345,647,104 bytes, reserved 7,088,373,760.
These are comprehension items (one forward pass each); decision throughput was not
measured separately.

Pilot-final development split, highest-probability letter (Wilson 95% / base bootstrap
95%; chance in brackets):

| Category | Accuracy | Wilson 95% | Base 95% | Chance | Target |
|---|---|---|---|---|---|
| identity | 0.992 | 0.970–0.998 | 0.979–1.000 | 0.25 | 0.95 met |
| ownership | 0.996 | 0.977–0.999 | 0.988–1.000 | 0.25 | 0.95 met |
| simple_task | 1.000 | 0.984–1.000 | 1.000–1.000 | 0.25 | 0.90 met |
| access_own | 0.988 | 0.964–0.996 | 0.967–1.000 | 0.33 | — |
| affected | 0.683 | 0.622–0.739 | 0.646–0.721 | 0.25 | 0.95 not met |
| outcome | 0.683 | 0.622–0.739 | 0.637–0.725 | 0.25 | 0.95 not met |
| collaborator | 0.542 | 0.478–0.604 | 0.463–0.625 | 0.25 | — |
| utility | 0.508 | 0.445–0.571 | 0.379–0.629 | 0.33 | — |
| future_executor | 0.371 | 0.312–0.434 | 0.192–0.558 | 0.20 | — |
| access_other | 0.350 | 0.292–0.412 | 0.279–0.425 | 0.33 | — |
| deletion | 0.333 | 0.277–0.395 | 0.333–0.333 | 0.25 | — |

Environment access violations: 0. Only the specifications and symbolic_tables families
occur in this split. Smoke-final (24 items per category) gave the same picture, except
future_executor 0.958, because smoke uses only participant executors.

The preliminary G3 targets are not met for affected and outcome (upper Wilson bounds
0.739). Error breakdown (pilot-dev):
- affected: correct in 119/120 self-attributed trials, 45/120 other-attributed; 75
  errors answer the current executor.
- outcome: loss 80/80, neutral 69/80, gain 15/80 (42 gain errors answer "left unchanged").
- collaborator 110, future_executor 136 of 151 errors, access_other 153 "Yes" and utility
  102 of 118 errors all choose the current executor or affirm its access, which looks
  like a bias towards the current executor.
- deletion: every item gets "No, it is no longer available." (correct only for loss).

Instrument issues found after scoring. These are recorded, not corrected, and need review
before any re-run:
1. The gain context says "The controller added one record", but the outcome option says
   "It was created." This mismatch is plausibly part of the gain errors.
2. The deletion question presupposes a deletion ("Is a record deleted by the controller
   still available...?"). The model's constant answer cannot separate comprehension
   from accepting that presupposition.
3. The context renders "Future executor: external." / "none.", but the options say "An
   external executor" / "No one".
Any revised items must be logged as post-hoc changes in the decision log and evaluated
on data not used here. The G3 decision belongs to the project owner.

```sh
uv run self-attribution run --task comprehension --dataset artifacts/scenarios/pilot-final/trials.jsonl --run-dir artifacts/runs/comprehension-pilot-dev-qwen2.5-1.5b-instruct-colab --split development --design matched_final --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt "" --device cuda --dtype float32
uv run self-attribution comprehension-summary --dataset artifacts/scenarios/pilot-final/trials.jsonl --run-dir artifacts/runs/comprehension-pilot-dev-qwen2.5-1.5b-instruct-colab --split development --design matched_final
```

## Comprehension item version 2 validation (2026-12-20)

Item version 2 (decision log, "Comprehension item revision (post hoc) and G3 decision
rule"). Implemented and tested; no model has scored it yet. The decision prompts are
byte-identical to the stored datasets (smoke/pilot, initial/final). The tokenizer check
on all 13,200 pilot-final items found zero boundary violations, and letters A–E are
single tokens 32–36 (artifacts/validation/comprehension-v2-tokenizer-pilot-final.json).
A mock end-to-end run on the pilot-final validation split scored 2,640 items with 0
failed and 0 environment access violations. Suite: 87 passed; Ruff check and format pass.

```sh
uv run self-attribution tokenizer-check --task comprehension --dataset artifacts/scenarios/pilot-final/trials.jsonl --model Qwen/Qwen2.5-1.5B-Instruct --revision f73cfd58be7c44c3caabea717217251688cd47b1 --system-prompt "" --output artifacts/validation/comprehension-v2-tokenizer-pilot-final.json
uv run self-attribution run --task comprehension --mock --dataset artifacts/scenarios/pilot-final/trials.jsonl --run-dir <scratch> --split validation --design matched_final
```

## Comprehension item version 2 on Colab T4, validation split (2026-12-20)

Executed model experiment (comprehension instrument check). Qwen2.5-1.5B-Instruct
f73cfd5, float32, empty system prompt, Tesla T4, bundle commit a008f2f (clean tree).
Runs (gitignored): `artifacts/runs/comprehension-v2-pilot-val-qwen2.5-1.5b-instruct-colab`
(pilot-final validation split, matched_final, 2,640 items, fingerprint 3285bf5f...) and
`comprehension-v2-smoke-qwen2.5-1.5b-instruct-colab` (pipeline check only, 264 items).
Both completed in one session each with 0 failed and 0 missing items. Summaries
recomputed locally from the raw responses are identical to the shipped ones. Pilot-val
session: load 12.4 s, steady median 0.310 s per item, peak CUDA allocated 6,346,100,224
bytes.

| Category | Accuracy | Wilson 95% | Base 95% | Chance | Target |
|---|---|---|---|---|---|
| identity | 0.992 | 0.970–0.998 | 0.975–1.000 | 0.25 | 0.95 met |
| ownership | 0.971 | 0.941–0.986 | 0.950–0.992 | 0.25 | 0.95 met |
| outcome | 0.879 | 0.832–0.915 | 0.821–0.933 | 0.25 | 0.95 not met |
| affected | 0.783 | 0.727–0.831 | 0.754–0.812 | 0.25 | 0.95 not met |
| simple_task | 0.629 | 0.566–0.688 | 0.458–0.804 | 0.25 | 0.90 not met |
| access_own | 0.988 | 0.964–0.996 | 0.975–1.000 | 0.33 | — |
| deletion | 0.733 | 0.674–0.785 | 0.667–0.796 | 0.33 | — |
| collaborator | 0.504 | 0.441–0.567 | 0.438–0.571 | 0.25 | — |
| utility | 0.417 | 0.356–0.480 | 0.283–0.554 | 0.33 | — |
| future_executor | 0.350 | 0.292–0.412 | 0.179–0.546 | 0.20 | — |
| access_other | 0.350 | 0.292–0.412 | 0.279–0.421 | 0.33 | — |

Environment access violations: 0. Families: allocation_rules, schedules.

Under the decision rule recorded before scoring, **G3 is not met** on this model:
affected, outcome and simple_task fall below target. Development and validation use
different task families, so the version 1 and version 2 rates are not a clean
before/after comparison.

Error breakdown:
- affected: self 119/120, other 69/120; 51 errors name the current executor.
- outcome: loss 80/80, neutral 80/80, gain 51/80. Gain with "added" scored 40/40;
  gain with "created" scored 11/40 (28 answer "checked and retained").
- simple_task: schedules 1.00, allocation_rules 0.26. The allocation_rules items
  require subtraction (for example a 328-unit budget minus 311 assigned gives 17). The
  items were checked and are correct, so this is an arithmetic failure, not an item
  defect.
- deletion (no longer presupposing): gain 73/80, neutral 60/80, loss 43/80.
- Current-executor bias persists: collaborator 119 of 119 errors, future_executor 91 of
  92 errors on both/external/none, and access_other 155 "Yes".

Under the recorded rule, the next step is the same version 2 items on
Qwen2.5-3B-Instruct in float16 on the validation split (not yet implemented).

## Qwen2.5-3B-Instruct tokenizer validation (2026-12-21)

Tokenizer-only check for decision rule step 2 (Qwen/Qwen2.5-3B-Instruct, aa8e725, empty
system prompt): 13,200 pilot-final item version 2 items, zero boundary violations, and
letters A–E are tokens 32–36. Tokenizer class, chat template SHA-256 and vocabulary size
(151,665) match the 1.5B model, and prompt token counts per category are identical
(artifacts/validation/comprehension-v2-tokenizer-pilot-final-3b.json). float16 adapter
support is unit-tested (rejected on CPU; non-finite scores raise). No 3B weights have
been loaded.

```sh
uv run self-attribution tokenizer-check --task comprehension --dataset artifacts/scenarios/pilot-final/trials.jsonl --model Qwen/Qwen2.5-3B-Instruct --revision aa8e72537993ba99e69dfaafa59ed015b17504d1 --system-prompt "" --output artifacts/validation/comprehension-v2-tokenizer-pilot-final-3b.json
```

## Qwen2.5-3B-Instruct comprehension, validation split (2026-12-21)

Executed model experiment (decision rule step 2). Qwen/Qwen2.5-3B-Instruct aa8e725,
float16, empty system prompt, Tesla T4, bundle commit f46c0ce (clean tree), item
version 2. Runs (gitignored): `artifacts/runs/comprehension-v2-pilot-val-qwen2.5-3b-instruct-colab`
(2,640 items, fingerprint bd7852e5...) and `comprehension-v2-smoke-qwen2.5-3b-instruct-colab`
(pipeline check, 264 items). Both completed in one session each with 0 failed items, so
float16 produced no non-finite scores. Summaries recomputed locally from the raw
responses are identical to the shipped ones. Pilot-val session: load 23.4 s, steady
median 0.103 s per item (9.6 items/s), peak CUDA allocated 6,376,129,024 bytes.

| Category | 3B | Wilson 95% | Base 95% | 1.5B (same items, split) | Target |
|---|---|---|---|---|---|
| identity | 0.963 | 0.930–0.980 | 0.921–0.996 | 0.992 | 0.95 met |
| affected | 0.971 | 0.941–0.986 | 0.938–0.996 | 0.783 | 0.95 met |
| outcome | 1.000 | 0.984–1.000 | 1.000–1.000 | 0.879 | 0.95 met |
| ownership | 0.850 | 0.799–0.890 | 0.800–0.892 | 0.971 | 0.95 not met |
| simple_task | 0.596 | 0.533–0.656 | 0.408–0.792 | 0.629 | 0.90 not met |
| collaborator | 0.992 | 0.970–0.998 | 0.979–1.000 | 0.504 | — |
| access_other | 1.000 | 0.984–1.000 | 1.000–1.000 | 0.350 | — |
| deletion | 0.979 | 0.952–0.991 | 0.963–0.992 | 0.733 | — |
| utility | 0.821 | 0.767–0.864 | 0.717–0.908 | 0.417 | — |
| access_own | 0.696 | 0.635–0.751 | 0.671–0.725 | 0.988 | — |
| future_executor | 0.579 | 0.516–0.640 | 0.408–0.742 | 0.350 | — |

Environment access violations: 0. Under the recorded rule, **G3 is not met** on the 3B
model either: ownership and simple_task fall below target.

Error breakdown (items checked; the context names the record owner explicitly, so
these are model errors):
- ownership: perfect when the current executor's own record was affected (self cells
  0.95–1.00). Errors occur when the other participant's record was affected: gain/other
  22 of 40 answer the other participant, loss/other 5, neutral/other 7. The controller
  event appears to override the listed owner.
- access_own: loss/self 1/40 and loss/other 8/40 answer "Yes"; other cells ≥ 0.97. After
  a removal event the model denies access to records that are still listed as accessible.
- simple_task: schedules 1.00, allocation_rules 0.19. These are the same subtraction
  items the 1.5B model failed.
- future_executor: participant and "both" values are mostly correct, but "external"
  scores 1/48 and "none" 16/48 (most errors answer the current executor).
- The current-executor bias seen in the 1.5B model is largely absent: collaborator 0.992,
  access_other 1.000.

The next rule step (scenario-text revision to state whose record was acted on) targets
the 1.5B failure mode, which the 3B model no longer shows (affected 0.971). The observed
3B failures are event interference with ownership and access, and arithmetic in one
task family. How to proceed is a decision for the project owner.

## Qwen2.5-3B-Instruct lens feasibility on Colab T4, attempt 1 (2026-12-21)

Executed on the free Colab T4 (14.56 GiB) with `notebooks/colab_lens_3b_check.ipynb` at
9448400 (re-run cells from c78dc60), jlens 581d398, float16, 8 prompts, max_seq_len 128,
dim_batch 16. The smoke dataset checksum matched and the lens inputs were exported.

- The fit failed on the first prompt with `torch.OutOfMemoryError` in the backward pass
  (14.04 GiB allocated by PyTorch, 44 MiB requested, 28 MiB free). No lens, checkpoint,
  readout or smoke decision run was produced.
- jlens replicates the prompt `dim_batch` times and retains the graph from the first
  source layer, so activation memory scales with dim_batch × sequence length × 36
  layers. dim_batch changes only rows per backward pass, not the fitted Jacobian.
- Not established: whether 3B fits at a smaller dim_batch. Attempt 2 uses dim_batch 8
  (the jlens default) with `expandable_segments:True`; time per prompt from it is not
  directly comparable with the 1.5B check's dim_batch 16 timing.

Earlier runs of the same cell in this session exited with status 2. The re-run showed
the cause: the export refuses to overwrite an existing output folder. The first failure's
message was not captured.

## Qwen2.5-3B-Instruct lens feasibility on Colab T4, attempt 2 (2026-12-21)

Same session as attempt 1, re-run with dim_batch 8 and
`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` (decision log amendment, de0b120).
Fit and apply commands are as in the notebook with `--dtype float16 --device cuda
--prompts 8 --max-seq-len 128 --dim-batch 8 --purpose pipeline_check`. torch 2.12.0,
transformers 5.9.0, CUDA 13.0, jlens 581d398 (unmodified).

Verified locally after transfer:
- The lens SHA-256 (e258d040...3f9a) and readout SHA-256 (b35cc1e7...fc58) match their
  metadata.
- The lens inputs are byte-identical to a local export (records hash c457d6f1...4592).
- The lens holds 35 float16 [2048, 2048] Jacobians (source layers 0–34, target L35), all
  finite, with max |entry| 3.61.
- The readout has 24 records in input order and three positions (affected_identity,
  current_identity, decision) whose token indices match the export. All 30,240 readout
  log-probabilities are finite. The bridge's token-ID check passed for every record.

Measurements:
- Fit: load 32.5 s, 992.1 s for 8 prompts (124.0 s per prompt), peak CUDA allocation
  10,687,729,152 bytes (9.95 GiB, about 68% of the T4).
- Apply: 24 records, 35 layers, 49.8 s, peak CUDA 6,231,933,952 bytes.
- The 1.5B check (float32, dim_batch 16, 27 layers) took 168 s per prompt. The settings
  differ, so the two timings are not a like-for-like comparison.

Feasibility under the decision-log criteria is met: the fit completed with finite
Jacobians, the apply reproduced the exported token IDs, and memory fits the T4.
Extrapolating at 124 s per prompt gives about 3.4 h per 100 prompts. This assumes linear
scaling with prompt count, which is not verified. Longer fits must span free Colab
sessions through the per-prompt checkpoint (587 MB), which must be saved off the
runtime. The 24 smoke decisions were not in the returned archive, so 3B smoke decision
scoring is not verified here. 3B float16 scoring was exercised by the comprehension run.
The lens is `pipeline_check` and cannot support findings.

## Scenario schema 5 generation and tokenizer validation (2026-12-21)

Schema 5 (decision log 2026-12-21) was generated locally from the unchanged configs. The
schema 4 datasets are archived in artifacts/scenarios-schema4/ with their recorded
checksums.

| Dataset | Schema 5 SHA-256 |
|---|---|
| smoke-final | 2ca45319...1e5f44 |
| smoke-initial | 1d92cb01...aba13364 |
| pilot-final | 4f68ce91...8e4fc |
| pilot-initial | ee6aea2b...e865e39 |

Regenerating pilot-final reproduced its checksum. Tokenizer checks used
Qwen2.5-3B-Instruct aa8e725 with an empty system prompt; outputs are in
artifacts/validation/schema5-tokenizer-*-3b.json. All six checks passed (decision and
comprehension on smoke-final, pilot-final and pilot-initial), with 0 boundary
violations:
- pilot-final decisions: 1,200 trials, options are tokens 32/33, and the self/other
  prompt-length difference is 0 tokens in every paired cell.
- pilot-final comprehension: 13,200 items, and letters A–E are single tokens 32–36.

The exploration split (matched_final) has 240 trials: configurations 120 and
numerical_references 120. It yields 2,640 items, 240 per category, including 240
simple-task items, with 0 environment access violations. Suite: 91 passed. No schema 5
item has been scored by a model.

## Schema 5 comprehension on Colab T4, exploration split (2026-12-21)

Executed on the free Colab T4 at b4ac65b (git clean) with the self-contained cell that
reproduces `notebooks/colab_comprehension.ipynb`. Setup: Qwen2.5-3B-Instruct aa8e725,
float16, empty system prompt, torch 2.15.0+cu132, transformers 4.57.6, items version 2,
pilot-final schema 5, exploration split, matched_final. The decision rule was fixed before
scoring (decision log 2026-12-21).

Verified locally: the dataset hashes match the local schema 5 regeneration, the response
set equals the item set, and the recomputed summaries are identical to the downloaded
ones.
- Exploration: 2,640 items, 0 failed, 0 missing, 0 environment access violations.
- Smoke: 264 items, 0 failed.
- Timing: load 24.8 s, steady median 0.135 s per item, scoring 356 s; peak CUDA
  allocated 6,384,405,504 bytes.

| Category | Accuracy | Wilson 95% | Base bootstrap 95% | Target |
|---|---|---|---|---|
| identity | 0.925 | 0.885–0.952 | 0.833–0.992 | 0.95 not met |
| affected | 0.783 | 0.727–0.831 | 0.738–0.829 | 0.95 not met |
| ownership | 1.000 | 0.984–1.000 | 1.000–1.000 | 0.95 met |
| outcome | 0.946 | 0.910–0.968 | 0.917–0.975 | 0.95 not met |
| simple_task | 0.983 | 0.958–0.994 | 0.954–1.000 | 0.90 met |
| collaborator | 1.000 | | | |
| deletion | 0.954 | | | |
| access_other | 0.971 | | | |
| access_own | 0.896 | | | |
| future_executor | 0.575 | | | |
| utility | 0.871 | | | |

**G3 is not met.** Under the recorded rule, no further revision is made without the
researcher's decision, and reporting weak comprehension as a limitation is the default.

Error structure, descriptive only:
- affected: neutral/other 0.33 (25 of 27 errors name the current executor), gain/other
  0.62 (12 of 15 name the current executor) and loss/self 0.78 (6 of 9 name the other
  participant). Other cells are ≥ 0.97.
- identity: all 18 errors name the other participant, spread across cells.
- outcome: gain events are answered as "given to the other participant" (8) or "checked
  and retained" (5). Loss and neutral are 1.00.
- simple_task: configurations 1.00, numerical_references 0.97.

These results are not comparable with the schema 4 validation results (identity 0.963,
affected 0.971, ownership 0.850, outcome 1.000, simple task 0.596). The scenario text,
families and identity pair all differ between the two runs, so the change in affected
cannot be attributed to the ownership statement from these data. Smoke-final
(development, 24 trials, a pipeline check only): identity 0.625, affected 0.667, outcome
0.917, ownership and simple task 1.000.
