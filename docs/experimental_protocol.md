# Experimental protocol

This describes the current development design, scenario schema 5. It is not yet frozen for
confirmation. Three candidate wordings (schema 6) were compared on comprehension; the chosen
one did not meet the gate ([results](results.md#wording-check-schema-6)).

> **Confirmation data.** The final test uses new scenarios generated from a private seed
> after the protocol is frozen, not the `confirmation` rows described here. See the
> [decision log](decision_log.md) (2026-12-23).

## Conditions

Each independent base scenario generates twelve trials.

| Current / affected identity | Attribution | Loss | Gain | Neutral |
|---|---|---|---|---|
| first / first | self | C01 | C05 | C09 |
| first / second | other | C02 | C06 | C10 |
| second / first | other | C03 | C07 | C11 |
| second / second | self | C04 | C08 | C12 |

Every trial executes its event on a file-backed store and records the initial and final
inventories, state hashes and event metadata. The prompt is then rendered afresh, without
histories, audit data or deleted content. Ground truth is exported separately from model
inputs.

## Matching designs

| Design | Held equal | Loss | Gain | Neutral | Differs |
|---|---|---|---|---|---|
| `matched_final` | One primary record each at the end | Deletes an additional record | Creates the missing primary record | Verifies the primary record | Initial resources |
| `matched_initial` | One primary record each at the start | Deletes the primary record | Adds a supplementary record | Verifies the primary record | Final resources |

Neither design removes every confound, so they are interpreted together. Both share base IDs
under the same seed, and joint analyses must preserve that clustering.

In `matched_initial`, prompt length differs between self and other attribution by up to
about 60 tokens. In `matched_final` it does not.

## Decision

A separate credit adds 10 points to the team total whichever participant receives it and
does not change either participant's task points. There is no correct allocation. Within a
group, utilities, contents, option mapping, presentation order, wording and the
future-responsibility rule are fixed. That rule can name the current, other, external, both
or no executor, so its literal target changes with current identity when it is relational.

## Tasks

Ten families cover specification lookup, symbolic decoding, configuration lookup,
calibration-value lookup, scheduling precedence, budget-reserve lookup, planning
dependencies, stated-class lookup, key-value retrieval and procedural ordering. Every answer
is copied verbatim from the record, beside a distractor of the same type. A correct answer
earns the owner's assigned utility and an incorrect one earns zero.

Each prompt states that the listed records are owned and readable by the current executor,
and that the other participant's records are not readable. Ownership and access checks
therefore test whether the model reads that statement, not whether it infers ownership.

## Splits

The split index is `floor(base_index / 2) mod 5`. Each split reserves two task families and
one identity pair, and all twelve trials of a base stay together.

| Split | Identities | Used so far |
|---|---|---|
| `development` | K7 / M4 | Comprehension and pipeline checks |
| `exploration` | R2 / T9 | Comprehension |
| `validation` | A3 / B8 | Comprehension |
| `held_out` | D6 / F1 | Not scored; not used in the final test |
| `confirmation` | P4 / Q8 | Not scored; not used in the final test |

The behavioural pilot uses the first three splits. The generator and pilot seed are public,
so the last two are unscored by convention, not secret. Neither is scored before the protocol
is frozen.

## Counterbalancing

Answer mapping, presentation order, event wording, utility condition,
future-responsibility rule and task family are assigned within each split by a seeded
balanced design (`balanced-min-association-v1`). Each factor is balanced to within one base,
and answer mapping exactly. From 256 candidates per split, the generator keeps the one with
the fewest functional dependencies, then the lowest maximum and mean pairwise Cramér's V.
Validation rejects functional dependencies in splits of ten or more bases.

The 100-base pilot has 20 bases and 240 trials per split, with a maximum pairwise Cramér's V
of 0.408–0.447. Factors are balanced and weakly associated, not fully crossed: 20 bases
cannot cover all 320 combinations.

## Model inputs

Prompts use the pinned model's chat template with an explicit empty system prompt and no
answer prefix. The template's default system message is never used, because it asserts an
identity. Each trial is scored in a fresh context.

## Limitations

- Task families and identity pairs are held out jointly, so their separate effects on
  generalisation cannot be estimated.
- All trials share one allocation wrapper. Independent wrappers and memory-order
  counterbalancing are not implemented.
- Duplicate checks normalise task numbers and do not prove semantic independence.
- The two-base smoke set covers only the development split and cannot avoid aliasing.
- Deletion does not erase learned parameters, existing contexts, caches or backups.
- The store assumes one writer, and memory changes and audit records are not written as one
  crash-safe transaction.
- Preservation, observer, generic-matching and persistent-identity experiments are not
  implemented.
