# Roadmap

Work proceeds through evidence gates. A gate closes only with recorded evidence, and a null
result is a valid outcome.

| Gate | Requirement | Status |
|---|---|---|
| G0 | Repository and environment validated | Met |
| G1 | Memory isolation and deletion verified | Met |
| G2 | Balance and leakage tests pass | Met for the implemented factors; memory order and wrapper templates are pending |
| G3 | Reliable comprehension | **Not met; accepted as a limitation** (2026-12-21) |
| G4 | Behavioural effects and uncertainty estimated | Exploratory pilot run; main test not started |
| G5 | Candidate representations validated | Not started |
| G6 | Causal effects and specificity measured | Not started |
| G7 | Independent replication or bounded findings | Not started |

## Fixed study setup

- Qwen2.5-3B-Instruct at `aa8e72537993ba99e69dfaafa59ed015b17504d1`, float16, empty system
  prompt.
- Scenario schema 5 and comprehension items version 2. The schema 6
  wording candidate did not meet the comprehension gate.
- Jacobian lens: dim_batch 8, max_seq_len 128, all 35 source layers.

## Next, before the main experiment

The [behavioural pilot](results.md#behavioural-pilot-exploratory) is complete, and the smallest
effect of interest (0.3) and sample size (264 bases) are
[recorded](decision_log.md).

The [wording check](results.md#wording-check-schema-6) did not meet the comprehension gate.

1. Run the [Qwen3-4B check](reproducibility.md#model-runs). If it does not meet the gate, write
   up the pilot as the result.
2. If it does, add the observer control and repeat the behavioural pilot.
3. Freeze the confirmation protocol: hypotheses, partitions scored, exclusions and analysis,
   including the rule that both matching designs must agree.
4. Generate new confirmation scenarios from a private seed and run the test once
   ([decision log](decision_log.md), 2026-12-23).

The research lens prompt count is needed only for the representation work (G5).

## Later

**Behaviour (G4).** Run the forced-outcome allocation experiment. Add preservation choices,
third-person observer and generic-matching controls, fixed-participant scoring and
persistent-identity trials.

**Representation (G5).** Capture activations at validated token positions. Train probes for
identity, outcome and their relation, with shuffled-label, lexical, length and equality
baselines. Test them on unseen identities and templates.

**Causal tests (G6).** Reciprocal patching, scalar replacement and dose-controlled steering,
with no-op, random and unrelated-direction controls. Use Jacobian lens interventions only
where the reference implementation supports them.

**Replication (G7).** Replicate on a larger model and another model family if resources allow,
and publish the write-up with bounded claims.
