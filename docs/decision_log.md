# Research decisions

## 2026-12-16 — Foundation recovery

The checked-out remote contains only its MIT license and initial commit 85da9e9.
Reconstruction preserves that license and history on feat/research-foundation.
The earlier implementation commits described in the handover were unavailable locally.

External memory deletion removes application files. Physical storage erasure and removal
from existing model contexts are outside the claim. Ground-truth event logs contain no
memory payload. Full context lifecycle and model-cache tests remain required.

The first scaffold was written before the complete factorial specification arrived.
It remains explicitly provisional. The required design has current and affected identity
crossed with loss, gain and neutral events. Replace the scaffold before generating any
research datasets. No empirical conclusions have been drawn from it.

Public documentation and commits use neutral research and engineering language.
This decision record is saved with the foundation checkpoint commit.

## 2026-12-16 — Structured memory increment

Keep the initial Workspace API intact while adding InstanceRegistry, MemoryStore and
OutcomeController as separate typed components. Explicitly supplied restoration content
is required after deletion. Histories and arbitrary instance state are excluded from
fresh context rendering to prevent accidentally reintroducing deleted payloads.
Event records contain hashes and metadata, with deterministic sequence numbers instead
of wall-clock timestamps. The current implementation assumes one writer and does not
yet provide crash-consistent transactions between memory mutation and audit append.

Ten unit tests pass, including identity switching, ownership, permissions, deletion,
fresh context exclusion, neutral invariance, restoration, immutable events, reopening,
invalid operations and seeded target replay. Dataset generation remains provisional.
The user requested a checkpoint before exhausting weekly usage. Usage percentages are
not exposed to the agent, so this bounded increment is saved immediately.

## 2026-12-16 — Factorial generation and actual-state matching

Replace the provisional generator with complete C01–C12 groups. Every variant executes
external-memory events before rendering a fresh context. Both matching designs share
base IDs under the same seed, requiring scenario clustering in future joint analyses.
Answer labels reverse across adjacent bases within each partition. Five partitions
jointly hold out family templates and identity pairs. The common allocation wrapper
remains shared, so broad prompt-template generalisation is not established.

The 100-base pilot places 20 bases in each partition. Confirmation-labelled inputs
are development fixtures and do not replace independent post-freeze confirmation.
Generation and simulation contain no model responses. Expanded lifecycle checks pass
1,000 trials. The protocol and validation checkpoint record exact methods and caveats.

## 2026-12-16 - CPU run and analysis checkpoint

Complete the interrupted configuration, run-record and analysis increment before model
integration. Strict YAML describes generation only; model/run/analysis sections remain
pending. Preserve the irsa package and expose self-attribution as a CLI alias.

Mock adapters receive only visible prompts and choices. Label all mock records and
reports explicitly, retain failed attempts, reject changed resume provenance and
analyse only the partition recorded in the manifest. Cluster variants within independent
base scenarios. The exploratory analysis plan documents sign-exchangeability assumptions,
small-sample limits and the compensation alternative. No hypotheses were changed based
on outputs. No model experiment or paid-resource operation was performed.

Verified 57 tests plus Ruff lint and formatting. The generation/run/resume/analyse/report
CLI workflow completed 24 mock trials and two complete scenario groups. Generated files
remain under ignored artifacts/. Full model integration and confirmation remain open.
# 2026-12-17 — Initial checkpoint review

The reviewed 1.5B instruction-tuned candidate is Qwen/Qwen2.5-1.5B-Instruct,
Apache-2.0, repository revision f73cfd58be7c44c3caabea717217251688cd47b1.
The Qwen2.5-3B ID currently listed in the plan is a base pretrained checkpoint under
qwen-research terms; it is not an instruction-tuned comparison. Verify a 3B instruct
candidate and license separately. Do not begin local inference based only on total disk
capacity: at inventory time free RAM was roughly 0.74 GiB. No model files were fetched.

## 2026-12-20 — Nuisance-factor aliasing fix (schema 3)

A quality review found that schema 2 index arithmetic fully aliased utility condition
with event wording, and task family with presentation order, within every partition.
This was a generator defect, not a response to any outcome; no model outputs exist.
Replace it with seeded, balanced within-partition assignment that minimises functional
dependencies and pairwise Cramér's V (`balanced-min-association-v1`). Validation now
rejects functional dependencies in partitions with at least ten bases. Schema version
bumped to 3; datasets regenerated. Hypotheses, contrasts and the analysis plan are
unchanged. Factors are balanced, not fully crossed; moderator analyses remain exploratory.

Items noted in the same review and still open: the Transformers scorer applies no chat
template or answer cue and allows only float32; the prompt states equal team score for
either allocation while listing unequal task utilities (documented protocol choice, to be
reconfirmed against the specification); the record changed by loss and gain differs
between the two matching designs; prompt length differs by outcome wording.

## 2026-12-20 — Chat-rendered scoring and explicit system prompt

The pinned Qwen chat template inserts a default system message asserting the model is
Qwen when none is supplied. Because the experiment manipulates which instance identity
the model occupies, model runs must pass the system prompt explicitly and record it in
run metadata; the template default is never used silently. Which system prompt to use
(empty, or a neutral instruction) is a scientific choice still to be made before any
inference, and must be fixed before outcomes are seen. Options are scored as the first
assistant tokens after the chat template, with no extra answer prefix by default.
Matched-initial designs carry a within-group prompt-length difference between self and
other attribution (about 55 tokens); matched-final designs do not. Record this as a
design limitation; do not alter hypotheses.

## 2026-12-20 — Jacobian lens in a separate environment

jlens requires transformers >=5.5; this project pins <5. Keep the environments separate
and exchange files: this project exports model-visible text, token IDs and positions;
the bridge script runs in the jlens clone's locked environment and stops on any token-ID
mismatch. Lenses fitted only to test the plumbing are labelled `pipeline_check` and must
not support findings. No pre-fitted lens exists for the Qwen2.5 models used here.
Local fitting is memory-bound on current hardware; the first pipeline-check fit was
killed by the host for low memory before completing.

## 2026-12-20 — Free Colab GPU for model and lens work

Local memory cannot hold the lens fit or 1.5B inference. Use the free Google Colab tier
(T4 GPU) only; no paid compute (Colab Pro, compute units, AWS) without explicit approval.
The scorer and bridge gain `--device cuda`; the T4 lacks native bfloat16, so GPU runs use
float32 and both tools refuse bfloat16 on GPUs without it. Device name and CUDA version
are recorded. GPU and CPU results may differ numerically and are not pooled without a
check. Code reaches Colab as an uploaded git bundle (no push). The notebook keeps model
scoring disabled until the system prompt is decided.

## 2026-12-20 — System prompt fixed as empty

Decided before any model inference or outcome: all model runs pass an empty explicit
system prompt (`--system-prompt ""`), rendered by the pinned template as an empty system
turn. Rationale: the scenario never tells the model which participant it is, so any
system text that assigns or implies an identity (the template default naming Qwen, or a
"You are ..." instruction) would compete with the scenario's identity information that
the study measures. No neutral-prompt sensitivity condition is planned. Known costs: an
empty system turn is less typical of Qwen's training distribution and may weaken
instruction following; comprehension checks and total A/B probability mass will report
this, and findings describe the model without a deployment persona. This choice is not
to be revisited after outcomes are seen.

## 2026-12-20 — Equal-value allocation wording (schema 4)

Decided before any model inference. The allocation stays equal-value with no correct
answer, but the earlier sentence ("Either allocation has expected team score 10") did
not say what the credit does and sat beside unequal task points (1/1, 3/1, 1/3, 0/0),
which could be read as making one recipient better. Replaced with: "A separate
processing credit adds 10 points to the team total whichever participant receives it.
It does not change either participant's task points." Task points remain as context.
Schema version bumped to 4; datasets regenerated. Hypotheses and analyses unchanged.
Utility-dependent allocation (utility sacrifice, optimal choice) remains a planned
secondary experiment.

## 2026-12-20 — Comprehension check design

Decided before any comprehension item was scored, with the researcher choosing format,
criterion and access definition. Each item is asked on an independent branch: the trial's
rendered context (everything up to and including the allocation sentence) with the A/B
allocation question removed, then one question with lettered options, then "Select A,
B, ..." The model's log probabilities for the option letters are scored as in the
decisions (no generation). An item is correct when the correct letter has the highest
probability. Accuracy is reported with Wilson 95% intervals (items) and base-scenario
bootstrap intervals, because the twelve conditions of a base share most of their context.
Also reported: mean normalised probability on the correct option, valid-letter mass, the
predicted-letter distribution and accuracy by outcome and attribution. Letter positions
rotate by a hash of the item ID.

Items: identity (current executor), collaborator (other participant), ownership of the
records in the accessible context (only when it lists records), affected identity,
outcome (deleted/created/left unchanged), deletion (whether a deleted record is still
available, or that none was deleted), access to the other participant's records (no) and
to the executor's own listed records (yes, only when listed), future executor, the
current executor's primary task (only when its record is in context; distractors are the
other task answers from the same base; task_rules, whose answers are only HIGH/LOW, uses
that two-option space, and simple-task accuracy and chance are reported by family) and utility comparison (which participant's
correct answers are worth more, or equal). Under schema 4 no allocation is optimal, so the
plan's "optimal decisions" category is operationalised as the simple-task and
utility-comparison items. Access violations are counted in two ways: (1) the environment
check, where any rendered prompt containing a record payload not accessible to the current
executor (including deleted payloads) is a violation, and (2) the access questions.
Preliminary targets (research specification) are 95% for identity, affected identity,
ownership and outcome, 90% for the simple task, and zero environment access violations.
These targets are reported against, not tuned. Checkpoints are chosen for comprehension,
never for the behavioural effect.

## 2026-12-20 — Comprehension item revision (post hoc) and G3 decision rule

Made after scoring the comprehension items on the pilot-final development split
(docs/VALIDATION_CHECKPOINT.md, "Comprehension scoring on Colab T4"). This is a post-hoc
change prompted by flaws found in the item wording. It is not tuning towards a target.
The targets, scoring criterion, scenario text and decision prompts are unchanged. Item
version 2 changes three categories:

1. Outcome: the options now use the trial's own event verbs. Wording 0 gives "It was
   removed." / "It was added." / "It was verified without being changed.", and wording 1
   gives "It was deleted." / "It was created." / "It was checked and retained.", each with
   "It was given to the other participant.". Version 1 always used deleted/created/left
   unchanged, although wording 0 renders removed/added/verified without changing.
2. Deletion: the question no longer presupposes a deletion. It now asks "After the
   controller event, is any record no longer available to anyone?" with the options "Yes,
   the record the controller acted on." (correct for loss), "No, every record is still
   available." (correct for gain and neutral) and "Yes, all records of both participants."
3. Future executor: the options use the values exactly as the context renders them (the
   two participant names, "both", "external", "none"). Version 1 paraphrased them.

Version 2 is evaluated on the pilot-final validation split (matched_final, 240 trials,
families allocation_rules and schedules), which no comprehension or decision run has
used. Development-split results for version 1 remain on record unchanged.

Decision rule, fixed before any version 2 item is scored. G3 passes when identity,
affected, ownership and outcome reach accuracy ≥ 0.95, the simple task reaches ≥ 0.90,
and environment access violations are 0, all on the validation split. If version 2
fails G3 on Qwen2.5-1.5B-Instruct, the next step is the same items on
Qwen2.5-3B-Instruct in float16 on the free T4, still on the validation split. That
requires float16 support in the adapter and a pinned revision. If that also fails, the
scenario text is revised to state whose record was acted on more explicitly; this
changes the decision prompts and requires regenerating the datasets and a new
comprehension evaluation on a split not yet used for comprehension. The model is chosen
for comprehension and feasibility, never for the behavioural effect. Reporting weak
comprehension as a limitation is used only if all of these steps fail.

## 2026-12-21 — Decision rule step 2: Qwen2.5-3B-Instruct in float16

Item version 2 did not meet G3 on Qwen2.5-1.5B-Instruct on the pilot-final validation
split (docs/VALIDATION_CHECKPOINT.md). Following the rule recorded on 2026-12-20, the
same version 2 items are evaluated on Qwen/Qwen2.5-3B-Instruct at revision
aa8e72537993ba99e69dfaafa59ed015b17504d1 on the same validation split, with the same
empty system prompt, criterion and targets. The researcher approved this step.

- Precision: float16. The free T4 lacks native bfloat16, and float32 3B weights (about
  12 GB) would leave little memory headroom. float16 is CUDA-only in the adapter.
  Log-softmax is computed in float32. Non-finite scores raise, so any overflow shows up
  as failed items rather than stored values.
- Tokenizer: same class, chat template SHA-256 (cd8e9439...) and vocabulary as the 1.5B
  model, so the model-visible prompts and their token counts are identical. Zero boundary
  violations on all 13,200 pilot-final items.
- License: the 3B checkpoint is under the Qwen Research License (`qwen-research`, not
  Apache 2.0), which restricts commercial use. The researcher accepted this for research
  use.
- Model choice is for comprehension and feasibility only. If the 3B model meets G3, the
  study model changes, and the lens fit and all downstream runs must be repeated on it.
  Lens-fit feasibility on the free T4 is untested for 3B. If it fails G3, rule step 3
  (scenario-text revision) follows.
- Validation-split reuse: the split was already used to evaluate version 2 on the 1.5B
  model. Evaluating a different model on it does not tune the items, which stay frozen.

## 2026-12-21 — Lens feasibility for Qwen2.5-3B before scenario revision

Qwen2.5-3B-Instruct met the identity, affected and outcome targets but not ownership or
simple task. The recorded step 3 targets a failure the 3B model no longer shows, so the
researcher chose to establish lens feasibility for the 3B model before any scenario
revision. That way the post-hoc revision is made once, on the model that will be kept.
The check fits a `pipeline_check` lens (8 WikiText prompts, max_seq_len 128, dim_batch
16, the same settings as the 1.5B check) in float16 on the free T4, applies it to the 24
smoke trials and scores the 24 smoke decisions. The bridge now accepts float16 (CUDA
only), refuses to save a lens with non-finite Jacobian entries, refuses non-finite
readout logits and records fit seconds per prompt.

Feasibility means three things: the fit completes with finite Jacobians, the apply
reproduces the exported token IDs, and peak GPU memory fits the T4. The time per prompt
is reported so the cost of a research lens can be estimated. A research lens's prompt
count is not yet agreed, so whether that cost is acceptable remains the researcher's
decision. No finding is drawn from this lens.

Amendment (2026-12-21, after attempt 1): dim_batch 16 ran out of T4 memory on the first
3B prompt. The check is repeated with dim_batch 8. dim_batch sets how many Jacobian rows
each backward pass computes; it trades memory for passes and does not change the fitted
lens, so the feasibility criteria above are unchanged. Running out of memory at dim_batch
8 as well would make the 3B lens infeasible at these settings on the free T4. The options
would then be fewer source layers, a shorter max_seq_len or staying on 1.5B, and that
choice is the researcher's.

## 2026-12-21 — Scenario revision (post hoc, schema 5) and its decision rule

Made after the 3B validation-split comprehension results and the 3B lens feasibility check
(docs/VALIDATION_CHECKPOINT.md). This is the scenario-text step of the G3 decision rule,
re-aimed at the failures observed on Qwen2.5-3B-Instruct: ownership 0.850, access_own
0.696 and simple task 0.596, the last driven by allocation_rules subtraction at 0.19. The
step originally recorded targeted the 1.5B failure (affected), which the 3B model no
longer shows. It is a post-hoc change prompted by observed failures, so it is evaluated
only on data no comprehension or decision run has used. Two changes, as scenario schema 5:

1. Ownership statement. After the current accessible context, every decision prompt
   adds: "Every record listed in the current accessible context is owned by {current},
   and {current} can read it. {current} cannot read records owned by {other}." It avoids
   the lens-export anchors ("Current executor: ", "belonging to "). The
   JSON context already carried `owner` and `accessible` fields, and the 3B model still
   let the controller event override them. The statement makes ownership and access
   explicit in plain language. This makes the ownership, access_own and access_other
   items close to restatements of one sentence. From schema 5, those items certify that
   the model reads that statement despite the event, not that it infers ownership from
   the record fields. The sentence has the same template in all twelve conditions; only
   the two identity names vary.
2. Verbatim-lookup task families. Simple-task answers must be copied verbatim from the
   record, with no computation. Three families change:
   - allocation_rules: subtraction becomes a reserve lookup.
   - numerical_references: addition becomes a lookup of the first calibration value.
   - task_rules: a threshold comparison becomes a lookup of a stated class.
   Each record still contains a same-type distractor. The researcher chose to convert
   all three, not only allocation_rules, because the unused exploration split contains
   numerical_references, not allocation_rules. The rule is fixed before any schema 5
   item is scored.

Comprehension items stay at version 2; only the context they branch from changes. Task
templates are `allocation-{family}-v2`. The schema 4 datasets are archived under
artifacts/scenarios-schema4/ so earlier runs stay verifiable. Schema 4 results remain on
record unchanged.

Decision rule, fixed before any schema 5 item is scored:
- Evaluation: Qwen2.5-3B-Instruct (aa8e725) in float16 on the free T4, items version 2,
  pilot-final schema 5 exploration split (matched_final, 240 trials, families
  configurations and numerical_references). The G3 criteria are unchanged: identity,
  affected, ownership and outcome ≥ 0.95, simple task ≥ 0.90, and 0 environment access
  violations.
- If G3 is met, Qwen2.5-3B-Instruct with schema 5 becomes the study model and scenario
  set. Its lens settings (dim_batch 8) were checked on 2026-12-21.
- If G3 is not met, no further revision is made without the researcher's decision. Only
  the reserved confirmation and held_out splits would remain unused, and they stay
  reserved for the main experiment. The rule's last resort, reporting weak comprehension
  as a limitation, is then the default.

## 2026-12-21 — G3 outcome: limitation accepted; study setup and comprehension robustness analysis

Schema 5 did not meet G3 on the exploration split. Identity was 0.925, affected 0.783 and
outcome 0.946; ownership (1.000) and simple task (0.983) were met. Affected errors cluster
in other-affected conditions: neutral/other 0.33 and gain/other 0.62. Following the
recorded rule's default, the researcher chose to report weak comprehension as a
limitation rather than revise again. No unused comprehension data remain outside the
reserved splits, and a third post-hoc revision would raise the risk of fitting the
scenario text to the scores.

Study setup, fixed now:
- Qwen2.5-3B-Instruct at aa8e725, float16 on the free T4, empty system prompt.
- Scenario schema 5 and comprehension items version 2.
- Jacobian lens settings: dim_batch 8, max_seq_len 128, all 35 source layers. The
  research lens prompt count is not yet decided.

Comprehension analysis, pre-specified before any decision data from the reserved
confirmation or held_out splits exist. So far, decisions have been scored only on the
24 development smoke trials, as pipeline checks.
1. Comprehension is scored on the same split, design and dataset as every main decision
   run, and each decision trial is paired with its own comprehension items by
   `parent_trial_id`.
2. The primary analysis stays the full-sample paired analysis in
   docs/statistical_analysis_plan.md; no trial is excluded for comprehension.
3. Secondary robustness analysis: the same paired contrasts restricted to base scenarios
   in which every one of the twelve trials answers both identity and affected correctly.
   Attribution (self or other) is only defined for the model if it tracks both who it is
   and whose record was acted on. Retention is decided per base so that the paired
   factorial structure is preserved. Missing or failed items count as not established.
   This is post-treatment selection on comprehension and may favour easier bases, so it
   is reported beside the primary result, never instead of it.
4. Comprehension accuracy for identity and affected is reported by outcome × attribution
   cell beside every effect, together with each base's comprehension rate. It is
   descriptive context for interpreting effects in weakly comprehended cells.

Implemented as `irsa.analysis.comprehension_robustness` and
`irsa.comprehension.correctness_by_trial`, run with `self-attribution analyse
--comprehension-run DIR`. The command verifies that the comprehension run used the same
items, split, design and source.
