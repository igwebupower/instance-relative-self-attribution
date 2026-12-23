# Results

**The main experiment has not been run.** Everything below is a comprehension check or a
pipeline check. None of it tests the research hypotheses.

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

Comprehension is weak in the final setup, and this is reported as a limitation. The scenario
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

Run 4, the final setup.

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
