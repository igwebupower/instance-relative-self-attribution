# Project status

## Resume point (2026-12-21)

Branch `feat/research-foundation`, pushed to origin on 2026-12-22. The free Colab T4 run
completed and has been verified (docs/VALIDATION_CHECKPOINT.md, "Colab GPU pipeline
check"). The pipeline-check lens fit and apply worked, and all 24 smoke decisions were
scored without failures. Comprehension was scored on the T4 (smoke-final and the pilot-final
development split; docs/VALIDATION_CHECKPOINT.md, "Comprehension scoring on Colab T4"):
identity, ownership and simple-task targets met; affected and outcome (0.683 each) did not
meet 95%. Three item-wording issues were found after scoring and are recorded, not fixed.
Item version 2 (post-hoc wording fix and a G3 decision rule fixed in
advance, decision log 2026-12-20) was scored on the pilot validation split: G3 not met on
Qwen2.5-1.5B-Instruct (affected 0.783, outcome 0.879, simple task 0.629). Under the
rule, the next step is Qwen2.5-3B-Instruct in float16 (aa8e725, qwen-research licence):
scored on the validation split: identity, affected and outcome met, but ownership 0.850
and simple task 0.596 not met, so G3 is not met. The recorded step 3 does not target the
observed failures. 3B lens feasibility checked on the T4 (dim_batch 8; dim_batch 16 ran
out of memory): fit finite, tokens matched, peak 9.95 GiB, 124 s per prompt. The
re-aimed step 3 is implemented as scenario schema 5: an ownership statement and
verbatim-lookup task families (decision log 2026-12-21, rule fixed before scoring).
Datasets regenerated (schema 4 archived in artifacts/scenarios-schema4/). Scored on the exploration
split: ownership 1.000 and simple task 0.983 met, but identity 0.925, affected 0.783 and
outcome 0.946 not met, so G3 is not met. Decided: weak comprehension is reported as a
limitation; the study setup is fixed (3B float16, schema 5, items v2, lens dim_batch 8),
and a comprehension-conditioned robustness analysis is pre-specified and implemented
(`analyse --comprehension-run`). Throughput and
memory are now recorded automatically in run manifests. Local lens exports
from before schema 4 (smoke-final-0p5b, smoke-final-1p5b) are stale. Local lens fits are
memory-bound (7.75 GiB RAM); do not restart them unprompted. Decided: empty system prompt;
equal-value allocation reworded (schema 4).

Repository recovered from a license-only initial commit. Origin points to
https://github.com/igwebupower/instance-relative-self-attribution.git.

Implementation in progress. Comprehension checks and pipeline checks have been run on
Qwen2.5 models. The main experiment has not been run, and no findings on the research
hypotheses exist. The dated notes below record the state at the time they were written.
The complete handover, sections 1–31, has now been received.
The dataset module now implements the twelve-condition factorial design and both
matching designs using executed external-memory transitions. Each design has validated
24-trial smoke and 1,200-trial pilot inputs. Generated files remain outside Git history.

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

Verified commands include `uv sync` and `uv run pytest -q` with thirty passing tests
after adding the factorial generator and expanded workspace lifecycle simulation.
`uv run ruff check .` and `uv run ruff format --check .` passed.
`uv run irsa simulate --trials 1000 --output artifacts/validation/workspace.json`
passed all 1,000 expanded lifecycle checks in 104.40 seconds. These cover the registry,
permissions, loss/gain/neutral/restoration, ownership, fresh contexts and event audits.
Dataset generation with seeds 42 and 1729 passed validation for both designs. See
docs/VALIDATION_CHECKPOINT.md for counts and checksums. No model inference was run.
Git and installed development tools require elevated execution in this session due to
sandbox access restrictions. No paid resources have been provisioned.

Research specification and an exploratory statistical plan are now documented in
docs/research_specification.md and docs/statistical_analysis_plan.md. Strict YAML
generation configurations cover smoke and pilot inputs for both matching designs.
The CLI supports atomic resumable CPU mock execution, provenance-checked paired
analysis, and reports explicitly labelled as non-empirical fixtures. Failures and retry
history are retained. Analysis clusters complete twelve-trial groups by base scenario,
with bootstrap intervals, sign-flip tests and Holm adjustment for two contrasts.
These methods have synthetic fixture tests, not empirical model validation.
The analysis now also reports descriptive Cohen's dz and leave-one-base-out means;
these summaries do not replace raw effects or uncertainty intervals.
It now breaks out the primary interaction by generated utility condition. Fixed-participant
scores and task utility outcomes remain unimplemented because no task-answer data exists.

The local CLI workflow generated 24 matched-final smoke inputs, completed and resumed
24 mock responses without failures, analysed two complete bases and rendered
artifacts/runs/mock-resume-checkpoint/report.md. No model inference was run.
See docs/reproducibility.md and docs/VALIDATION_CHECKPOINT.md for commands and provenance.

Hardware inventory on 2026-12-17: Windows 11 Home, Python 3.13.5, Intel Core i5-13500H
(12 cores, 16 logical processors), 8,123,256 KiB visible RAM (about 7.75 GiB), and
779,724 KiB free RAM at inspection. C: had 509,722,226,688 bytes total and
68,298,298,880 bytes free (about 64 GiB). Graphics: Intel Iris Xe, reported 2 GiB
adapter memory; NVIDIA tooling was absent. This is a point-in-time snapshot. The
limited available RAM and integrated graphics make checkpoint selection and runtime
measurement essential; no model feasibility run has yet been attempted.

Schema 3 checkpoint (2026-12-20): a quality review found that schema 2 index arithmetic
fully aliased utility condition with event wording and family with presentation order.
Nuisance factors are now assigned by seeded balanced within-partition design
(`assign_nuisance`), and validation rejects functional dependencies in partitions of ten
or more bases. All four datasets were regenerated; pilot partitions show no dependencies
and maximum pairwise Cramér's V of 0.408–0.447. Suite: 62 tests passed; Ruff passed.
A 24-trial mock smoke run, analysis and report completed on the new data. See
docs/VALIDATION_CHECKPOINT.md. No model inference was run.

Model-integration checkpoint (2026-12-20): `uv sync --locked --extra model` installed
torch 2.15.0+cpu and transformers 4.57.6 (650 MB site-packages, 474 MB torch). Only
the pinned Qwen2.5-1.5B-Instruct tokenizer files (11 MB) were downloaded; no weights.
The adapter now renders the chat template with an explicit, recorded system prompt
(the Qwen template otherwise inserts "You are Qwen, created by Alibaba Cloud...", an
identity claim that would confound instance-identity manipulations), validates token
boundaries, supports CPU bfloat16 or float32, scores single-token options with one
forward pass, and is reachable through `run --model`. `tokenizer-check` validated all
2,448 smoke and pilot prompts with an empty system prompt: zero boundary violations,
options A/B are token IDs 32/33. Matched-final self/other prompts have identical token
counts; matched-initial self-loss prompts are about 55 tokens shorter and self-gain about
56 longer than their other-attribution counterparts, a length confound inherent to that
design. Suite: 66 passed; Ruff passed. Free RAM at check was 1.49 of 7.75 GiB, below
what bfloat16 1.5B inference needs (about 3.5–4 GB), so inference was not attempted.

Jacobian lens checkpoint (2026-12-20): the local clone of anthropics/jacobian-lens
(commit 581d398, Apache-2.0) runs in its own locked environment (transformers 5.9.0,
torch 2.12.0); its 32 tests passed. This project adds `export-lens-inputs` (chat-rendered
text, exact token IDs and current-identity, affected-identity and decision positions,
with no ground truth) and `scripts/jlens_bridge.py fit|apply`, which runs in the jlens
environment and rejects any token-ID mismatch. Export validated on the real 0.5B and
1.5B tokenizers (24 smoke records each). A 2-prompt pipeline-check lens fit on
Qwen2.5-0.5B-Instruct (bfloat16, 64 tokens, dim_batch 8) was started twice: the first
run was stopped because of a missing checkpoint directory (fixed); the second was killed
by the host for low system memory before completing its first prompt (process peak about
1.8 GB earlier). No lens has been fitted or applied. See docs/jacobian_lens.md.
Suite: 69 passed; Ruff passed.

Colab GPU path (2026-12-20, implemented and unit-tested, not yet executed): `--device
cuda` for `self-attribution run`/`tokenizer-check`/`export-lens-inputs` and the bridge;
`notebooks/colab_gpu_checks.ipynb` runs tests, regenerates and checksums smoke-final,
exports lens inputs, fits a pipeline-check lens on Qwen2.5-1.5B-Instruct in float32 and
applies it, then scores the 24 smoke trials. Free tier only. Suite: 70 passed.

System prompt decided (2026-12-20, before any inference): empty, no sensitivity condition.

Colab GPU run executed (2026-12-20): pipeline-check lens fit/apply and 24 smoke decisions
on a free T4; see VALIDATION_CHECKPOINT.md. These are plumbing checks, not findings.

Run timing (implemented and unit-tested, not yet executed on a GPU): each `run` invocation
appends a session to the manifest with per-trial latency (first trial apart as warm-up),
model load seconds and peak CUDA memory after the first trial and for the session. These
stay outside the run fingerprint. `notebooks/colab_timing_run.ipynb` runs one uninterrupted
24-trial smoke scoring in a fresh folder on the free T4. Suite: 72 passed.

Comprehension checks (implemented, unit-tested and scored on Qwen2.5-1.5B-Instruct on a T4;
results in docs/VALIDATION_CHECKPOINT.md): design
recorded before scoring (decision log, 2026-12-20). `src/irsa/comprehension.py` builds
independent-branch lettered items in 11 categories from each trial's decision context,
with the allocation question removed (`render_context`; decision prompts are byte-identical,
smoke checksum unchanged). `run --task comprehension` scores the letters with the N-option
scorer, `comprehension-summary` reports accuracy, Wilson and base-bootstrap intervals,
chance, letter distributions, by-family and by-cell accuracy, and environment access
violations, and `tokenizer-check --task comprehension` validates boundaries. Pilot-final
has 13,200 items and pilot-initial 12,600; zero boundary violations, letters A–E are tokens
32–36. All ten families are covered (task_rules uses its two-option HIGH/LOW space). Mock
end-to-end run: 264 smoke items, 0 failures, 0 access violations, near-chance accuracy as
expected. `notebooks/colab_comprehension.ipynb` scores smoke-final, then the pilot-final
development split, on the free T4. Suite: 86 passed.

Next work, in order: (G3 limitation accepted, 2026-12-21) decide the research lens prompt
count, then the power analysis and frozen confirmation protocol; the timing notebook is optional (runs now record timing automatically).
The experimental protocol records current generation and splitting decisions.
Model/run YAML configs, memory reassignment, independent wrapper templates, tokenisation balance,
memory-order augmentation and crash-consistent transactions remain incomplete.
Histories are excluded from rendered contexts. Persistent-context experiments require
a separately validated rebuilding strategy. Isolation is at application level.

This checkpoint follows 77d3286 on branch feat/research-foundation.
Previous checkpoints are ecb0312 and f522571, following initial commit 85da9e9.
The checkpoint commit hash can be retrieved with `git log -1 --oneline`.

The complete handover has been translated into an ordered, checkable task list in
docs/IMPLEMENTATION_PLAN.md. There are no missing handover sections.

Current checkpoint verification: `uv run pytest -q` passed 57 tests in 7.06 seconds;
`uv run ruff check .` and `uv run ruff format --check .` passed (30 Python files).
Official model-card review on 2026-12-17: Qwen2.5-1.5B-Instruct reports Apache-2.0,
1.54B parameters and 28 layers. Qwen2.5-3B (the currently proposed 3B ID) is a base
pretraining checkpoint, explicitly not recommended for conversation, and lists
qwen-research license. It is not an appropriate like-for-like instruction model and
requires separate license review. Start feasibility with the 1.5B instruct checkpoint;
verify a suitable 3B instruct checkpoint before comparing. Exact immutable revisions
remain unpinned, and no weights were fetched.
The official Hugging Face commit history identifies f73cfd58be7c44c3caabea717217251688cd47b1
as the reviewed 1.5B Instruct repository revision. The model files total about 3.1 GB
on the repository page. This fits current free disk space, but current free RAM was only
about 0.74 GiB at the inventory snapshot, so do not attempt inference until memory
availability is reassessed and an appropriate CPU dtype/quantization strategy is chosen.
