# Roadmap

Work proceeds through evidence gates. A gate closes only with recorded evidence, and a null
result is a valid outcome.

| Gate | Requirement | Status |
|---|---|---|
| G0 | Repository and environment validated | Met |
| G1 | Memory isolation and deletion verified | Met |
| G2 | Balance and leakage tests pass | Met for the implemented factors; memory order and wrapper templates are pending |
| G3 | Reliable comprehension | **Met** by Qwen3-4B (2026-12-31); not met by the Qwen2.5 models |
| G4 | Behavioural effects and uncertainty estimated | Exploratory pilots run on two models; main test paused |
| G5 | Candidate representations validated | Not started |
| G6 | Causal effects and specificity measured | Exploratory gain/loss swap prepared, not run |
| G7 | Independent replication or bounded findings | Not started |

## Fixed study setup

- Qwen3-4B at `1cfa9a7208912126459214e8b04321603b3df60c`, float16, empty system prompt, thinking
  disabled.
- Scenario schema 6 with the `event_last_named` wording, and comprehension items version 2.
- The Jacobian lens settings were checked on Qwen2.5-3B-Instruct only. Feasibility on Qwen3-4B
  must be rechecked before G5. The exploratory [swap](jacobian_lens.md#swapping-directions) uses a
  published Qwen3-4B lens instead of fitting one.

## Next, before the main experiment

**Paused on 2027-01-01** after the repeat pilot ([decision log](decision_log.md)). These steps apply
if the main test is taken up again.

The [model check](results.md#model-check-qwen3-4b) met the comprehension gate. The smallest effect
of interest stays 0.3 and the planned sample is 472 bases. The
[repeat pilot](results.md#repeat-pilot-qwen3-4b-exploratory) did not meet the agreement rule.

1. Settle whether the forced choice is acceptable when P(A) + P(B) is low.
2. Freeze the confirmation protocol: hypotheses, partitions scored, exclusions and analysis,
   including the rule that both matching designs must agree, and whether the comprehension filter
   includes outcome.
3. Generate new confirmation scenarios from a private seed and run the test once
   ([decision log](decision_log.md), 2026-12-23).

The research lens prompt count is needed only for the representation work (G5).

## Later

**Behaviour (G4).** Run the forced-outcome allocation experiment. Add preservation choices,
generic-matching controls, fixed-participant scoring and
persistent-identity trials.

**Representation (G5).** Capture activations at validated token positions. Train probes for
identity, outcome and their relation, with shuffled-label, lexical, length and equality
baselines. Test them on unseen identities and templates.

**Causal tests (G6).** Reciprocal patching, scalar replacement and dose-controlled steering,
with no-op, random and unrelated-direction controls. Use Jacobian lens interventions only
where the reference implementation supports them.

**Replication (G7).** Replicate on a larger model and another model family if resources allow,
and publish the write-up with bounded claims.
