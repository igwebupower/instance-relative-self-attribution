# Decision log

Dated design decisions, oldest first. Entries from 2026-12-20 onwards are kept as they were
written, so that the rules fixed before each scoring run can be checked; only file
references have been updated. The engineering entries before that date are condensed. The
unabridged originals are in the
[repository at d702910](https://github.com/igwebupower/instance-relative-self-attribution/tree/d702910/docs).

"The researcher" is the project owner. G3 is the comprehension gate in the
[roadmap](roadmap.md). Paths under `artifacts/` are local outputs and are not committed.

## 2026-12-16 — Foundations

- **Deletion.** Deleting a memory removes the application's file and excludes it from fresh
  contexts. Physical erasure and removal from existing model contexts are not claimed.
- **Context.** Interaction histories and arbitrary instance state are excluded from rendered
  contexts, so that deleted content cannot return. Audit records hold hashes and metadata only.
- **Design.** Every base scenario yields the complete twelve-condition group, C01–C12, with
  events executed before the prompt is rendered. Both matching designs share base IDs under
  the same seed, so joint analyses must cluster on them.
- **Splits.** Five partitions jointly hold out task families and identity pairs. The common
  allocation wrapper is shared, so generalisation across prompt templates is not established.
  Confirmation-labelled inputs are development fixtures and do not replace independent
  confirmation after the protocol is frozen.
- **Mock runs.** Mock adapters see only model-visible input, and their records are labelled.
  Failed attempts are retained, and a run cannot resume with changed provenance.
- **Analysis.** Variants are clustered within base scenarios. No hypotheses were changed
  based on outputs.

## 2026-12-17 — Initial model

Qwen/Qwen2.5-1.5B-Instruct (Apache-2.0) at revision
f73cfd58be7c44c3caabea717217251688cd47b1 is the first candidate. Qwen2.5-3B is a base
checkpoint, not an instruction-tuned one, so a 3B instruct model and its license need
separate review.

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
(docs/results.md, "Item version 1, 1.5B, development split"). This is a post-hoc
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
split (docs/results.md). Following the rule recorded on 2026-12-20, the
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
(docs/results.md). This is the scenario-text step of the G3 decision rule,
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

## 2026-12-23 — Final confirmation test uses new scenarios from a private seed

Decided before any main-experiment decision data exist. The generator and the pilot seed are
public, so the current `held_out` and `confirmation` rows can be rebuilt by anyone and cannot
serve as an independent test. This settles the inconsistency between the protocol and the
2026-12-21 entries, and replaces the statements there that reserve those two splits for the
main experiment.

The order is fixed:
1. Freeze the protocol: hypotheses, smallest effect of interest, sample size, exclusions,
   analysis and which partitions of the new dataset are scored. Record the commit.
2. The researcher then generates a new seed of at least 128 random bits and builds the
   confirmation dataset from the frozen generator. A short seed could be guessed, because
   base IDs are hashes that include it.
3. The seed, its configuration file and the dataset stay out of the repository, issues, pull
   requests and shared notes. Only the dataset's SHA-256 is published, before scoring.
4. The confirmation test is run once. The seed is published with the results, so that anyone
   can rebuild the dataset and check it against the SHA-256.

The current `held_out` and `confirmation` rows stay unscored until the freeze and are not part
of the final test. Any later use of them is exploratory. A private seed gives new scenarios
from the same task families and templates, so it does not test generalisation to new ones.

## 2026-12-23 — Behavioural pilot plan

Recorded before any pilot decision is scored. The pilot supplies two inputs to the sample
size: how much the paired contrasts vary between base scenarios, and how many base scenarios
pass the 2026-12-21 comprehension filter.

- **Setup:** the fixed study model, precision, system prompt, scenario schema 5 and item
  version 2.
- **Data:** the pilot `development`, `validation` and `exploration` splits under both matching
  designs, 60 base scenarios and 1,440 decisions. `held_out` and `confirmation` are not scored.
- **Comprehension:** scored again on the same splits and designs, so that every decision is
  paired with its own items.
- **Reported per design:** the pooled within-split standard deviation of each contrast with a
  bootstrap interval, for all bases and for retained bases; retention with a Wilson interval;
  comprehension by outcome × attribution cell; P(A) + P(B); and the share of A choices.
- **Status:** exploratory. The splits were already used for comprehension work, and scenario
  schema 5 was written after seeing validation-split errors. The pilot is not evidence for or
  against any hypothesis, and its data are not pooled with the confirmation test.
- **Effects withheld:** the pilot summary omits mean contrasts. The smallest effect of
  interest is recorded here before they are computed with `irsa analyse`, so that it is not
  fitted to the pilot estimate.
- **No tuning:** low retention or high variance may change the sample size or the feasibility
  of the study. They do not change the filter, the model or the scenario text without a new
  dated decision.

Implemented as `irsa pilot-summary` and `notebooks/colab_behavioural_pilot.ipynb`.

## 2026-12-23 — Smallest effect of interest and sample size

Recorded after the pilot's spread and comprehension retention were seen, and before any mean
contrast was computed. The pilot run was complete, with no failed trials ([results](results.md)).

- **Smallest effect of interest:** 0.3 in natural-log units, for each interaction and design.
  It is a difference of differences; as a single shift from an even choice it would move the
  probability from 50% to 57%. The researcher chose it as a judgement about what matters.
- **Sample size:** 264 base scenarios scored under both matching designs. This gives about 90%
  power for each contrast in each design at two-sided alpha 0.025, the strictest Holm step. It
  uses the upper limit of the pilot's bootstrap interval for the standard deviation, 1.38 for
  the noisiest case (loss minus gain, `matched_initial`). `scripts/pilot_power.py` computes and
  simulates it.
- **Assumption:** new scenarios vary about as much as the pilot's. Spread differed between
  pilot splits, so this may not hold.
- **Comprehension filter:** 3 of 60 bases passed in `matched_final` and 2 of 60 in
  `matched_initial`. At those rates 264 bases leave about 13 and 9, so the pre-specified
  robustness analysis will be very imprecise. The filter is unchanged.

The mean contrasts of the pilot are computed after this entry is committed. They do not change
the smallest effect or the sample size.

## 2026-12-23 — Wording revision (post hoc, schema 6), agreement rule and observer control

Made after the pilot. It takes effect when the researcher merges it, and it replaces the
2026-12-21 decision to keep schema 5 and report weak comprehension as a limitation. The reason
is that only 3 of 60 and 2 of 60 pilot bases passed the comprehension filter, so a main test on
schema 5 could not be interpreted. The mean contrasts of the pilot had been seen by then.

**Candidate wordings.** Each keeps the schema 5 text and changes how the event is stated. The
template is the same in all twelve conditions, and none says whether the affected participant is
the current executor.
1. `event_last`: the event sentence moves below the accessible context and ownership statement,
   introduced by "The context above was read after this event:".
2. `event_last_named`: the same, followed by "That record was owned by X, not by Y."
3. `recap`: the event stays in place, and a line before the allocation sentence restates the
   current executor and the owner of the record in the event.

With 2 and 3, the affected item largely tests whether the model reads a direct statement.

**Selection.** Comprehension only, on the pilot `development` split, `matched_final`, with the
fixed study model and item version 2. The wording with the most bases passing the
comprehension filter is chosen. Ties go to the higher weakest-cell accuracy over identity and
affected, then to the order above. No allocation decision is scored, so the choice cannot depend
on the effect.

**Confirmation.** The chosen wording is scored once on newly generated scenarios (public seed
20261223, `validation` and `exploration` splits, 40 bases per design). The gate is the G3
criteria, met separately in both designs: identity, affected, ownership and outcome ≥ 0.95,
simple task ≥ 0.90, no access violations and no failed items. Retention is reported beside it.
The scenarios are new, but their task families, templates and identity pairs are not.
- If the gate is met, the wording becomes the study wording and the behavioural pilot is
  repeated with it. The sample size is recomputed; the smallest effect of interest stays 0.3.
- If it is not met, no further wording is tried. A stronger model that fits free Colab, or
  stopping with the pilot as the result, is then the researcher's decision.

**Agreement rule.** The two designs gave different primary contrasts in the pilot, so this is
post hoc to the pilot and fixed before the main test. The main test supports self-attribution
only if loss minus gain has the same sign in both designs and its Holm-adjusted p value is below
0.05 in each. If they disagree, the result is reported as dependent on visible resources or
event history, not as self-attribution. Agreement is necessary, not sufficient: the observer
control must also differ.

**Observer control.** The repeat pilot adds trials in which the current executor is a third
party. It sees the same event and one participant's records, and allocates between the same two
participants. If the contrast for the participant whose records are shown matches the contrast
for self, the effect follows visible records and not self-attribution. It is built on the chosen
wording, so its text and analysis are recorded before the repeat pilot is scored.

## 2026-12-30 — Wording check outcome: gate not met

`recap` was selected on the development split (15 of 20 bases passed the filter) and did not meet
the gate on newly generated scenarios in either design. Identity, ownership and outcome were
below 0.95; affected and simple task were met ([results](results.md#wording-check-schema-6)).
Under the 2026-12-23 rule, no further wording is tried on this model, and schema 6 does not
become the study wording. Of the bases that passed the filter, only 5 of 40 and 7 of 40 also
answered outcome correctly in all twelve trials.

## 2026-12-30 — Stronger model check: Qwen3-4B, and its decision rule

The researcher chose to test one stronger model rather than stop. This is recorded before any
item is scored on it. It is post hoc to the pilot and to the wording check.

- **Model:** Qwen/Qwen3-4B at 1cfa9a7208912126459214e8b04321603b3df60c, Apache-2.0, float16 on
  the free T4. The weights are about 8 GB. It was chosen for size, license and support in the
  pinned Transformers range, before any measurement on these scenarios.
- **Prompt:** the empty system prompt is unchanged. Thinking is disabled by adding the text the
  model's own chat template adds for that setting, an empty `<think>` block. The notebook stops
  if the two differ. Scoring reads the next token, so reasoning before the answer is not tested.
- **Selection:** schema 5 and the three schema 6 wordings, comprehension only, on the pilot
  `development` split, `matched_final`. The wording that meets the most of the five G3 accuracy
  targets is chosen; ties go to the best worst margin to a target, then the most bases passing
  the filter, then the order schema 5, `event_last`, `event_last_named`, `recap`. The earlier
  rule ranked by the filter alone and so ignored the outcome errors `recap` caused. The same
  wordings are reused and no new one is written.
- **Confirmation:** the chosen wording is scored once on scenarios new to both models (public
  seed 20261230, `validation` and `exploration`, 40 bases per design). The gate is unchanged:
  every G3 criterion in both designs, and no failed items.
- **Also reported:** bases that pass the filter and answer outcome correctly in all twelve
  trials. Whether the main test's filter should include outcome is decided at the freeze.

If the gate is met, Qwen3-4B with that wording becomes the study setup. The behavioural pilot is
repeated on it with the observer control, the sample size is recomputed and lens feasibility is
rechecked. The smallest effect of interest stays 0.3. If the gate is not met, no further model
or wording is tried, and the pilot is written up as the result.

## 2026-12-31 — Model check outcome: gate met, Qwen3-4B becomes the study model

`event_last_named` was selected and met every G3 criterion on newly generated scenarios in both
designs, with no failed items ([results](results.md#model-check-qwen3-4b)). Under the 2026-12-30
rule, the study setup is now Qwen/Qwen3-4B at 1cfa9a7208912126459214e8b04321603b3df60c in float16,
with an empty system prompt, thinking disabled, the `event_last_named` wording (schema 6) and item
version 2. Results from Qwen2.5-3B-Instruct stay on record and are not pooled with new ones. No
allocation decision has been scored on Qwen3-4B.

## 2026-12-31 — Repeat pilot and observer control

Recorded before any allocation decision is scored on Qwen3-4B. The first pilot's mean contrasts,
from another model and wording, had been seen.

**Observer control (schema 7).** Each main trial has an observer twin with the same task records,
event, option order and wording. Only the executor changes: a third party that is "not one of the
workspace participants and owns no records" reads the records of the participant who was the
executor in the main trial. The future executor keeps its literal value from the main trial.
- **Score:** log P(participant whose records are shown) − log P(the other). Contrasts are then
  computed as in the main trials.
- **Difference:** main minus observer, paired by base scenario. If the main contrast only follows
  visible records or the event text, the difference should be near zero.
- **Limit:** in the main trials the executor is also a possible recipient of the credit, and its
  name appears more often. The control does not separate these from self-attribution.
- **Comprehension:** the five gate categories. The identity options are the two participants, the
  observer and "Both participants". The filter for the difference requires identity and affected
  to be right in all twelve main and all twelve observer trials.

**Data.** Seed 1729, `development`, `validation` and `exploration`, both designs: 60 base
scenarios, 1,440 main and 1,440 observer decisions, and their comprehension items. The
`development` rows chose the wording, on comprehension only. `held_out` and `confirmation` are
not scored.

**Agreement rule, made specific.** The 2026-12-23 rule says that the main contrast must differ
from the observer control. In each design, the loss-minus-gain difference must have the same sign
as the main contrast and a two-sided sign-flip p value below 0.05. Every condition must hold in
both designs, so the added tests need no further multiplicity correction.

**Sample size.** The smallest effect of interest stays 0.3 and also applies to the difference. The
planned size is the largest needed by loss minus gain, loss minus neutral and the loss-minus-gain
difference in either design, at 90% power, two-sided alpha 0.025 and the upper bootstrap limit of
each standard deviation. If that is not feasible on free Colab, the researcher decides before
means are computed.

**Order.** The notebook reports spread, comprehension, P(A) + P(B) and the share choosing A, but no
means. The sample size is recorded, then `irsa pilot-effects` computes the means. They do not
change the model, wording, control, filter or sample size. If observer comprehension misses a G3
target, or P(A) + P(B) is low enough to question the forced choice, that is reported and settled
at the freeze.

**Status.** Exploratory, not pooled with the main test, and not evidence for or against any
hypothesis.

## 2027-01-01 — Sample size recomputed from the repeat pilot

Recorded before any mean contrast of the repeat pilot is computed. The run finished at commit
6c4cd18 with 25,320 of 25,320 items scored and no failures; both summaries were reproduced byte for
byte from the raw responses.

**Planned sample: 472 base scenarios under both matching designs.** It replaces 264. By the
2026-12-31 rule, it is the largest of these, for an effect of 0.3:

| Bases needed at the upper limit of the SD | `matched_final` | `matched_initial` |
|---|---|---|
| Loss minus gain | 248 (SD 1.34) | 448 (SD 1.80) |
| Loss minus neutral | 308 (SD 1.49) | 430 (SD 1.77) |
| Loss minus gain, main minus observer | 156 (SD 1.06) | **472 (SD 1.85)** |

Simulated power is 0.89–0.90 in every cell. Power is per contrast; requiring all conditions in both
designs makes the power of the joint decision lower.

**Feasibility.** At the pilot's speed, scoring the same items takes about 11.5 hours on a T4. That is
feasible on free Colab over several resumed sessions, so the rule's infeasibility clause does not
apply.

**To settle at the freeze.** P(A) + P(B) was low: 0.52–0.77 in the main trials and 0.16–0.23 in the
observer trials, against at least 0.998 in the first pilot. Much of the probability falls on answers
other than A or B, above all for the observer, so the forced choice is open to question. Observer
comprehension met the G3 targets when averaged within each split and design.

## 2027-01-01 — Repeat pilot effects computed

Computed after the sample size above was committed (8129c7a). The agreement rule is not met: the main
loss-minus-gain contrast is large and negative in both designs, but its difference from the observer
is −0.24 (p = 0.10) in `matched_final` and +0.69 (p = 0.006) in `matched_initial`
([results](results.md#repeat-pilot-qwen3-4b-exploratory)). The result is exploratory. It changes
nothing in the model, wording, control, filter or sample size.

## 2027-01-01 — Stop after the pilot

The researcher chose to write up the repeat pilot as an exploratory result and not to run the main
test now. The protocol is not frozen, no private seed has been generated, and the `held_out` and
`confirmation` rows have not been scored. The main test can still be run later; the low P(A) + P(B)
would have to be settled first.

## 2027-01-01 — Exploratory Jacobian-lens swap of gain and loss

Recorded before any intervention is run on Qwen3-4B. The repeat pilot's means had been seen. This
is separate from the paused main test and does not count for or against any hypothesis.

**Question.** Does the credit choice depend on the model's internal representation of whether the
event was a gain or a loss? A positive result would show that the choice can be steered through that
representation. It would not show self-attribution: the pilot found nearly the same gain-loss effect
when the executor was a third party.

- **Data:** the loss and gain trials of the pilot `development`, `validation` and `exploration`
  splits, `matched_final`: 60 base scenarios, 480 trials. In this design a loss prompt and its gain
  prompt differ only in the event verb, so the real difference between them is the ceiling.
- **Lens:** the published Qwen3-4B lens from `neuronpedia/jacobian-lens` (479 WikiText prompts),
  pinned by commit and checksum. Its configuration does not state the model commit it was fitted
  on. Using it replaces a fit of several hours on a T4.
- **Swap:** the published formula ([method](jacobian_lens.md#swapping-directions)), in layers 14–32,
  which is the paper's band of 38–92% of depth. Strengths are 0.5, 1 and 2; **1 is primary**.
- **Positions:** two scopes. *Sentence* covers the event verb to the end of its sentence. *Onward*
  covers the event verb to the last prompt token. The paper uses every position. Earlier tokens
  cannot carry the event, and the lens was not fitted on the first 16.
- **Word pairs:** the event verbs in the prompt (removed/added or deleted/created), and lost/gained,
  which do not appear in it.
- **Controls:** two random directions and two unrelated word pairs (Monday/Friday, red/blue), given
  the same displacement at every layer and token, and a zero-strength run.
- **Reference:** the opposite trial's whole activations copied into the event sentence, in the same
  layers. It shows how much of the real difference those tokens carry. If this is near zero, a null
  result for the sentence swap says nothing about the lens.
- **Measure:** the change in log P(credit to the affected participant) − log P(credit to the other),
  signed towards the opposite outcome, averaged within each base scenario.

**Rule.** For a scope and word pair, the swap counts as changing the choice if, at strength 1, the 95%
bootstrap interval of its effect is above zero, the effect exceeds both the random and the unrelated
controls (sign-flip, Holm-adjusted over the eight comparisons, p < 0.05), and P(A) + P(B) stays at
least half its unchanged value. Other strengths, the split means and the lens readout are
descriptive. The layers, strengths and words are not tuned on the results.

**Changed after a software check, before the run.** The first version had the onward scope only. It
was tried on the CPU on two development prompts, a matched loss and gain. The swap lowered the
affected participant's credit in both, by 4.7 and 3.5, so it did not act as an exchange, and it cut
P(A) + P(B) from 0.87 to 0.08 in the loss trial. The lens told the two prompts apart in the event
sentence but not at the last token. The sentence scope and the copied-activation reference were
added for that reason, and both scopes are reported.

The final version was then tried on four development loss trials. Copying activations moved the
choice towards the gain result in all four, by 1.3 to 3.0. The sentence swap at strength 1 moved it
by at most 0.4, about as much as the controls. Nothing was changed after seeing this. These trials
are scored again in the run.
