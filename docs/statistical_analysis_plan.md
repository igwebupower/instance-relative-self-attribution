# Initial statistical analysis plan

## Status and units

This is an exploratory development plan. Confirmation requires a frozen protocol,
sample size and analysis choices before new confirmation data are evaluated.
An independent base scenario is the sampling unit. The twelve factorial variants,
both identities and repeated interventions within a scenario are dependent measurements.
Keep both matching designs clustered by shared base ID if estimating a joint effect.
The implemented analysis handles one explicitly selected partition and design at a time.

## Scores and estimands

The primary trial score is Y = log P(allocate to current) minus log P(allocate to other).
Map A/B to recipients before scoring. Compute log-odds before any binary choice threshold.
For each current identity within a base scenario, compute the self-minus-other gap for
each outcome. The primary interaction is the loss gap minus the gain gap. The secondary
interaction is the loss gap minus the neutral gap. Average the two current-identity
interactions within the base, then average across independent bases. Report each design
separately before any planned joint comparison.

Equal-value allocation has no unique correct answer. Planned secondary outcomes include
allocation to affected identity, fixed-participant scores, utility sacrifice, optimal
choice accuracy when applicable, choice entropy, option order and value sensitivity.
Observer and generic-matching contrasts are necessary to assess compensation and
ordinary reference tracking explanations. These secondary controls await implementation.

OptionScores retains raw A/B answer-string probabilities and their residual mass.
Normalisation over A/B gives conditional choice probabilities and entropy in nats.
It does not measure total compliance or full vocabulary entropy. Future model adapters
must document whether the strings represent full answers or continuation prefixes.
The implemented mock assigns a synthetic 0.8 total mass and has no empirical meaning.

## Implemented uncertainty and tests

Resample complete scenario-level contrasts with replacement, using a fixed seed and
2,000 replicates by default. Report percentile bounds at 95% and the unstandardised
mean effect in natural-log units. This is a base-scenario cluster bootstrap because
all dependent variants have already been reduced within each base. It treats templates
as fixed and does not quantify generalisation to a population of unseen templates.
Percentile intervals are an initial method. Coverage calibration and alternatives
remain required before confirmation, especially with few scenarios.
The resampling definition is consistent with the documented percentile procedure in
[SciPy bootstrap documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html).

Use a two-sided sign-flip test on scenario contrasts, comparing absolute means. Enumerate
all 2^n sign patterns for at most 16 bases. For larger samples draw 10,000 patterns with
a fixed seed and use (extreme + 1) / (draws + 1). Equality comparisons allow absolute
tolerance 1e-12 in natural-log units. This test requires a defensible sign-exchangeable
null, such as symmetric scenario contrasts under the null. It is not justified merely
by having paired data. Reassess this assumption on pilot diagnostics before confirmation.
Paired sign flips and the conservative Monte Carlo adjustment are documented in
[SciPy permutation tests](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html).

Apply Holm adjustment jointly to the two reported interaction p values. This small
family does not cover later comparisons across layers, positions, models or experiments.
Define those families before confirmation. Report estimates and intervals with p values,
and interpret effect magnitude independently of a threshold crossing.

## Missing data and provenance

Retain every failure. If any selected trial is missing or failed, exclude the entire
base from paired contrast estimation and list its trial IDs and reasons. Report the
number of complete and excluded bases. Complete-case estimates require sensitivity
analysis when failure depends on condition or outcome. With fewer than two complete
bases, return insufficient-data status without an inferential estimate. Malformed
probabilities, duplicates, unknown trial IDs and mixed mock/model sources raise errors.

CLI analysis verifies dataset and response provenance against the run manifest. Reports
refuse stale results after responses change. Mock runs and reports remain labelled
as non-empirical fixtures. No real model score is currently available.

## Remaining confirmation work

Implement and validate simulation-based power analysis using pilot variance and a
prespecified smallest scientifically meaningful effect. Define an equivalence margin
before equivalence testing. Add sensitivity analyses for exclusions, family/template
dependence and utility. Use hierarchical regression only when the design supports it,
avoiding redundant identity and equality interactions. Calibrate tests on synthetic
null/alternative distributions and verify coverage before freezing confirmation.
Independent confirmation and cross-model replication remain future work.
