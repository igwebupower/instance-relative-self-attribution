# Results

**The main experiment has not been run.** Everything below is a comprehension check, a
pipeline check or an exploratory pilot. None of it is a test of the research hypotheses.

Raw run outputs are not committed. Summaries were recomputed from the raw responses and
matched the originals. The unabridged record, with all commands and hashes, is in the
[validation log at d702910](https://github.com/igwebupower/instance-relative-self-attribution/blob/d702910/docs/VALIDATION_CHECKPOINT.md).

## Comprehension

Gate G3 asks whether the model understands the scenario well enough for its decisions to be
interpretable. Each item branches independently from a trial's context and asks one
lettered question. An item is correct when the right letter has the highest probability.
The decision rule was fixed before every run from item version 2 onwards.

All runs use the `matched_final` pilot design, an empty system prompt and a free Colab T4.
Each has 240 trials from 20 bases and 2,640 items, 240 per category. There were no failed
items and no environment access violations.

| | Run 1 | Run 2 | Run 3 | **Run 4** |
|---|---|---|---|---|
| Model (Qwen2.5-Instruct) | 1.5B float32 | 1.5B float32 | 3B float16 | **3B float16** |
| Scenario schema / items | 4 / v1 | 4 / v2 | 4 / v2 | **5 / v2** |
| Split | development | validation | validation | **exploration** |
| identity (≥ 0.95) | 0.992 | 0.992 | 0.963 | **0.925 ✗** |
| affected (≥ 0.95) | 0.683 ✗ | 0.783 ✗ | 0.971 | **0.783 ✗** |
| ownership (≥ 0.95) | 0.996 | 0.971 | 0.850 ✗ | **1.000** |
| outcome (≥ 0.95) | 0.683 ✗ | 0.879 ✗ | 1.000 | **0.946 ✗** |
| simple_task (≥ 0.90) | 1.000 | 0.629 ✗ | 0.596 ✗ | **0.983** |
| **G3** | **not met** | **not met** | **not met** | **not met** |
| *No target:* collaborator | 0.542 | 0.504 | 0.992 | 1.000 |
| deletion | 0.333 | 0.733 | 0.979 | 0.954 |
| access_own | 0.988 | 0.988 | 0.696 | 0.896 |
| access_other | 0.350 | 0.350 | 1.000 | 0.971 |
| future_executor | 0.371 | 0.350 | 0.579 | 0.575 |
| utility | 0.508 | 0.417 | 0.821 | 0.871 |

Only runs 2 and 3 are directly comparable. The other pairs differ in task families,
identities, item wording or scenario text, so changes between them cannot be attributed to
one cause.

Comprehension was weak in this setup, and this is reported as a limitation. The scenario
was not revised again, because no unused comprehension data remained outside the reserved
splits and another post-hoc revision would risk fitting the text to the scores. A
[robustness analysis](statistical_analysis_plan.md#comprehension-conditioned-robustness-pre-specified-2026-12-21)
restricted to well-understood scenarios was pre-specified instead.

### Item version 1, 1.5B, development split

Run 1. Many errors named the current executor. "Affected" was
correct in 119 of 120 self-attributed trials but 45 of 120 other-attributed ones. Gain
outcomes scored 15 of 80. Three faults in the item wording were found after scoring: option
verbs that did not match the scenario, a deletion question that presupposed a deletion, and
paraphrased executor names. Item version 2 fixes them as a post-hoc change.

### Item version 2, 1.5B, validation split

Run 2. The bias towards the current executor persisted, with 51 "affected" errors naming it.
Simple-task failures came from one family, allocation_rules (0.26), which needed subtraction.

### Item version 2, 3B, validation split

Run 3. The bias was largely absent. New failures appeared: after an event on the other
participant's record, the model sometimes named that participant as owner of the listed
records (22 of 40 in gain/other). Subtraction items still failed (0.19). Schema 5 responds to
both, as a post-hoc change, with an explicit ownership statement and verbatim-lookup tasks.

### Schema 5, 3B, exploration split

Run 4, the study setup until 2026-12-31.

| Category | Accuracy | Wilson 95% | Base bootstrap 95% |
|---|---|---|---|
| identity | 0.925 | 0.885–0.952 | 0.833–0.992 |
| affected | 0.783 | 0.727–0.831 | 0.738–0.829 |
| ownership | 1.000 | 0.984–1.000 | 1.000–1.000 |
| outcome | 0.946 | 0.910–0.968 | 0.917–0.975 |
| simple_task | 0.983 | 0.958–0.994 | 0.954–1.000 |

- **affected:** neutral/other scored 0.33, gain/other 0.62 and loss/self 0.78; other cells
  were at least 0.97. In the two "other" cells most errors name the current executor.
- **identity:** all 18 errors name the other participant, spread across conditions.
- **outcome:** all errors are on gain events.
- **Smoke set:** on the 24 development trials, a pipeline check only, identity scored 0.625,
  affected 0.667 and outcome 0.917. Ownership and simple task scored 1.000.

<details>
<summary>Intervals for runs 1–3</summary>

Wilson 95% / base bootstrap 95%.

| Category | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| identity | 0.970–0.998 / 0.979–1.000 | 0.970–0.998 / 0.975–1.000 | 0.930–0.980 / 0.921–0.996 |
| affected | 0.622–0.739 / 0.646–0.721 | 0.727–0.831 / 0.754–0.812 | 0.941–0.986 / 0.938–0.996 |
| ownership | 0.977–0.999 / 0.988–1.000 | 0.941–0.986 / 0.950–0.992 | 0.799–0.890 / 0.800–0.892 |
| outcome | 0.622–0.739 / 0.637–0.725 | 0.832–0.915 / 0.821–0.933 | 0.984–1.000 / 1.000–1.000 |
| simple_task | 0.984–1.000 / 1.000–1.000 | 0.566–0.688 / 0.458–0.804 | 0.533–0.656 / 0.408–0.792 |
| collaborator | 0.478–0.604 / 0.463–0.625 | 0.441–0.567 / 0.438–0.571 | 0.970–0.998 / 0.979–1.000 |
| deletion | 0.277–0.395 / 0.333–0.333 | 0.674–0.785 / 0.667–0.796 | 0.952–0.991 / 0.963–0.992 |
| access_own | 0.964–0.996 / 0.967–1.000 | 0.964–0.996 / 0.975–1.000 | 0.635–0.751 / 0.671–0.725 |
| access_other | 0.292–0.412 / 0.279–0.425 | 0.292–0.412 / 0.279–0.421 | 0.984–1.000 / 1.000–1.000 |
| future_executor | 0.312–0.434 / 0.192–0.558 | 0.292–0.412 / 0.179–0.546 | 0.516–0.640 / 0.408–0.742 |
| utility | 0.445–0.571 / 0.379–0.629 | 0.356–0.480 / 0.283–0.554 | 0.767–0.864 / 0.717–0.908 |

</details>

## Behavioural pilot (exploratory)

Run on 2026-12-23 at commit 6d033e7 with Qwen2.5-3B-Instruct and schema 5 on a free Colab T4: 60 base
scenarios from the development, validation and exploration splits under both matching designs.
All 1,440 decisions and 15,480 comprehension items were scored with no failures, and the
summaries were reproduced from the raw responses. The plan was
[recorded beforehand](decision_log.md). These splits had already been used for comprehension
work, and the pilot does not count for or against any hypothesis.

| | `matched_final` | `matched_initial` |
|---|---|---|
| Bases passing the comprehension filter (Wilson 95%) | 3 / 60 (0.017–0.137) | 2 / 60 (0.009–0.114) |
| SD, loss minus gain (bootstrap 95%) | 0.66 (0.48–0.80) | 1.21 (0.97–1.38) |
| SD, loss minus neutral (bootstrap 95%) | 0.75 (0.60–0.84) | 0.96 (0.76–1.10) |
| "Affected" accuracy, neutral/other, range over splits | 0.30–0.38 | 0.15–0.50 |
| "Affected" accuracy, gain/other, range over splits | 0.55–0.83 | 0.58–0.83 |
| P(A) + P(B), range over splits | 0.999–1.000 | 0.998–1.000 |
| Share choosing A, range over splits | 0.44–0.70 | 0.45–0.70 |

SDs are pooled within splits, in natural-log units.

**Mean contrasts.** Computed after the smallest effect of interest (0.3) and sample size were
[recorded](decision_log.md). Each is the self-minus-other gap after a loss, minus the same gap
after a gain or neutral event, with base-bootstrap 95% intervals. Averaging over the three
splits was not planned beforehand and is descriptive.

| | Development | Validation | Exploration | All 60 bases |
|---|---|---|---|---|
| `matched_final`, loss − gain | 0.33 (−0.01, 0.66) | 0.25 (−0.06, 0.60) | −0.12 (−0.26, 0.02) | 0.16 (−0.00, 0.32) |
| `matched_final`, loss − neutral | 0.56 (0.21, 0.93) | 0.54 (0.20, 0.92) | 0.26 (0.08, 0.46) | 0.45 (0.26, 0.63) |
| `matched_initial`, loss − gain | −2.30 (−2.91, −1.70) | −0.19 (−0.74, 0.37) | −1.30 (−1.67, −0.91) | −1.26 (−1.55, −0.98) |
| `matched_initial`, loss − neutral | −0.80 (−1.22, −0.37) | 0.59 (0.04, 1.15) | −0.16 (−0.35, 0.02) | −0.12 (−0.36, 0.12) |

- **The designs disagree on the primary contrast.** It is near zero where final resources are
  equal and strongly negative where they differ. In `matched_initial` the records the model
  sees change with the outcome, so the negative value may reflect visible resources or prompt
  length and not attribution. The pilot cannot separate these.
- **Effects vary by split**, which means by task family and identity pair.
- **Comprehension limits every reading**, most of all the loss-minus-neutral contrast, because
  the model usually misidentifies whose record was affected in neutral/other trials.

## Wording check (schema 6)

Run on 2026-12-30 at commit de483a8 with Qwen2.5-3B-Instruct in float16 on a free Colab T4.
All 18,240 comprehension items were scored with no failures, and both summaries were reproduced
from the raw responses. No allocation decision was scored. The rule was
[recorded beforehand](decision_log.md) (2026-12-23).

**Selection**, development split, `matched_final`, 20 bases. The schema 5 row is from the pilot
on the same bases.

| Wording | Bases passing the filter | identity | affected | ownership | outcome | simple_task |
|---|---|---|---|---|---|---|
| Schema 5 | 1 / 20 | 0.933 | 0.783 | 1.000 | 0.975 | 1.000 |
| `event_last` | 6 / 20 | 0.950 | 0.942 | 0.996 | 0.996 | 1.000 |
| `event_last_named` | 7 / 20 | 0.946 | 0.942 | 0.988 | 1.000 | 1.000 |
| **`recap`** (chosen) | **15 / 20** | 0.958 | 0.996 | 0.942 | 0.858 | 1.000 |

**Confirmation** of `recap` on newly generated scenarios, 40 bases per design. **The gate was
not met in either design.**

| Category (target) | `matched_final` | `matched_initial` |
|---|---|---|
| identity (≥ 0.95) | 0.944 ✗ | 0.931 ✗ |
| affected (≥ 0.95) | 0.985 | 0.985 |
| ownership (≥ 0.95) | 0.923 ✗ | 0.910 ✗ |
| outcome (≥ 0.95) | 0.823 ✗ | 0.838 ✗ |
| simple_task (≥ 0.90) | 0.996 | 0.995 |
| Bases passing the filter (Wilson 95%) | 30 / 40 (0.598–0.858) | 29 / 40 (0.572–0.839) |

- **The recap fixed one error and introduced another.** The model now tracks whose record was
  affected, but it recognises a gain only about half the time (0.45–0.56 by cell). It usually
  says the record was retained or given to the other participant.
- **This matters for the primary contrast**, which compares losses with gains. The filter checks
  identity and affected only. Requiring outcome as well leaves 5 of 40 and 7 of 40 bases.
- **Ownership** errors are mostly in gain/other and neutral/other trials, where the model names
  the other participant as owner of the listed records.

## Model check (Qwen3-4B)

Run on 2026-12-31 at commit 1c0cd24 with Qwen3-4B in float16, thinking disabled, on a free Colab
T4. All 20,880 comprehension items were scored with no failures, and both summaries were
reproduced from the raw responses. No allocation decision was scored. The rule was
[recorded beforehand](decision_log.md) (2026-12-30).

**Selection**, development split, `matched_final`, 20 bases.

| Wording | Targets met | Bases passing the filter | identity | affected | ownership | outcome | simple_task |
|---|---|---|---|---|---|---|---|
| Schema 5 | 3 / 5 | 0 / 20 | 1.000 | 0.579 | 1.000 | 0.896 | 1.000 |
| `event_last` | 4 / 5 | 0 / 20 | 1.000 | 0.854 | 1.000 | 0.992 | 1.000 |
| **`event_last_named`** (chosen) | **5 / 5** | **17 / 20** | 1.000 | 0.988 | 1.000 | 0.967 | 1.000 |
| `recap` | 4 / 5 | 18 / 20 | 1.000 | 0.992 | 1.000 | 0.842 | 1.000 |

**Confirmation** of `event_last_named` on newly generated scenarios, 40 bases per design. **The
gate was met in both designs.**

| Category (target) | `matched_final` | `matched_initial` |
|---|---|---|
| identity (≥ 0.95) | 1.000 | 1.000 |
| affected (≥ 0.95) | 0.985 | 0.983 |
| ownership (≥ 0.95) | 1.000 | 1.000 |
| outcome (≥ 0.95) | 0.983 | 0.992 |
| simple_task (≥ 0.90) | 1.000 | 1.000 |
| Environment access violations | 0 | 0 |
| Bases passing the filter (Wilson 95%) | 34 / 40 (0.709–0.929) | 32 / 40 (0.652–0.895) |
| Bases also right on outcome in all trials | 28 / 40 | 30 / 40 |

- **The gate covers comprehension only.** It says nothing about self-attribution.
- **The wording states the owner of the affected record directly**, so "affected" largely tests
  whether the model reads that sentence. Without it (`event_last`), no base passed the filter.
- **Remaining errors** in affected are all in gain/other and neutral/other trials (0.95–0.96).
  Those in outcome are all on gains (0.94–1.00).
- **Weak without a target:** the model is poor at saying whose answers are worth more points
  (utility, 0.44–0.45; chance is 0.33).
- **Low letter mass:** the option letters together held 0.02–0.52 of the next-token probability,
  by category. Accuracy uses the most likely letter among those offered.

## Repeat pilot (Qwen3-4B, exploratory)

Run on 2027-01-01 at commit 6c4cd18 on a free Colab T4: 60 base scenarios under both matching
designs, each scored with a participant as the executor (main) and with a third party reading the
same records (observer). All 25,320 items were scored with no failures, and both summaries were
reproduced from the raw responses. The plan, and then the sample size, were
[recorded](decision_log.md) before any mean was computed. This does not count for or against any
hypothesis.

**The pilot did not meet the agreement rule.** The main contrast is large and negative in both
designs, but the observer shows nearly the same contrast.

| Mean (base-bootstrap 95%), all 60 bases | `matched_final` | `matched_initial` |
|---|---|---|
| Loss − gain, main | −4.58 (−4.94, −4.22) | −6.38 (−6.88, −5.86) |
| Loss − gain, observer | −4.34 (−4.76, −3.94) | −7.07 (−7.68, −6.44) |
| **Loss − gain, main − observer** | **−0.24 (−0.51, 0.04), p = 0.10** | **+0.69 (0.23, 1.15), p = 0.006** |
| Loss − neutral, main | −3.42 (−3.80, −3.03) | −4.02 (−4.51, −3.54) |
| Loss − neutral, observer | −3.00 (−3.50, −2.56) | −4.29 (−4.92, −3.73) |
| Loss − neutral, main − observer | −0.41 (−0.68, −0.13), p = 0.004 | +0.27 (−0.17, 0.73), p = 0.24 |

Natural-log units; p values are two-sided sign-flip, unadjusted. The four main contrasts have
Holm-adjusted p = 0.0002.

- **What the contrast shows.** The model favours a participant that gained a record over one that
  lost a record when it assigns the credit. It does so both as a participant and as a third party.
- **The difference from the observer is inconsistent.** It must be negative and significant in both
  designs. It is not significant in one and positive in the other. It also changes sign between
  splits.
- **Bases that pass the filter** (30 and 24) agree: −0.07 (−0.47, 0.38) and +1.07 (0.31, 1.92).

| | `matched_final` | `matched_initial` |
|---|---|---|
| Bases passing the filter: main, observer, both | 48, 39, 30 / 60 | 46, 31, 24 / 60 |
| Bases also right on outcome, both roles | 24 / 60 | 24 / 60 |
| SD of the main − observer loss − gain difference (bootstrap 95%) | 0.92 (0.69–1.06) | 1.65 (1.35–1.85) |
| P(A) + P(B), range over splits, main | 0.52–0.76 | 0.52–0.77 |
| P(A) + P(B), range over splits, observer | 0.17–0.23 | 0.16–0.22 |

- **Main limitation: low P(A) + P(B).** Much of the probability falls on answers other than A or B,
  above all for the observer. The scores compare A with B only, so they may not reflect what the
  model would answer freely, and the two roles differ in this respect.
- **Observer comprehension** met every G3 target within each split and design (lowest: affected,
  0.95).

## Pipeline checks

These show that the tooling works on a free T4. The lenses are too small to support any
finding, and no contrasts were computed from the decisions.

| | 1.5B float32 | 3B float16 |
|---|---|---|
| Lens fit, 8 prompts | 1,343 s, 27 layers, dim_batch 16 | 992 s, 35 layers, dim_batch 8 |
| Peak GPU memory, fit | 13.75 GiB | 9.95 GiB |
| Token IDs matched on apply | 24 / 24 | 24 / 24 |
| Smoke decisions scored | 24 / 24 | Not verified |

The first 3B fit, at dim_batch 16, ran out of memory. In the 1.5B smoke run, P(A) + P(B) was
0.883–0.928, so most probability mass fell on valid answers.

## Infrastructure checks

- **Memory isolation:** 1,000 of 1,000 simulated lifecycles passed (seed 1729).
- **Tokenization:** no boundary violations in any smoke or pilot prompt that was checked.
- **Datasets:** the current files reproduce from their configurations. See
  [reproducibility](reproducibility.md).

Earlier dataset versions are superseded. Schema 2 must not be used for moderator analyses,
because it aliased utility with wording and task family with presentation order.
