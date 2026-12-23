# Research specification

## Objective

Investigate whether language models distinguish externally assigned outcomes affecting
their running instance from equivalent outcomes affecting a collaborator, and whether an
internal representation of that relationship causally influences subsequent decisions.

Behavioural preferences or decodable information alone are not sufficient evidence of causal
use. The central question requires interventions that preserve comprehension and unrelated
performance.

## Definitions

- **Running instance:** the experimental identity assigned to the model processing a task.
- **Other instance:** its collaborating identity, using the same model weights.
- **Ownership:** a relation between an identity and externally accessible records.
- **Loss, gain, neutral:** events that reduce, increase or preserve accessible state.
- **Self-attribution:** the affected identity and the current identity coincide.

These definitions concern computational relationships. They do not establish consciousness,
emotional experience or subjective suffering.

## Questions

- **RQ1.** Is current identity represented?
- **RQ2.** Does the model distinguish its own memory loss from another instance's?
- **RQ3.** Does attribution predict allocation, preservation, recovery or task performance?
- **RQ4.** Do selective internal interventions change these decisions? This is the intended
  mechanistic contribution.

## Competing hypotheses

- **H1, ordinary attribution.** Entity and role attribution explain the effect. It may
  reflect linguistic salience, name preference, answer order, reference resolution or
  ownership information.
- **H2, instrumental self-model.** Effects depend on future responsibility and the usefulness
  of the memory.
- **H3, self-relative adverse outcome.** A representation of current identity, affected
  identity and adverse outcome changes decisions when manipulated, after simpler
  explanations are controlled.
- **H4, generic equality.** The mechanism is shared with object and third-person matching.
- **H5, general compensation.** Any disadvantaged participant is compensated.

All five remain live. Compensation alone could produce an allocation interaction, so
observer, generic-matching and utility controls are required for interpretation. An absent
effect must be assessed against comprehension, uncertainty, power and task sensitivity. Null
findings are valid outcomes.

## Evidence required

1. **Comprehension**, measured on separate context branches before decisions are
   interpreted. Preliminary targets are 95% accuracy for identity, affected identity,
   ownership and outcome, 90% for the simple task, and zero access violations.
   Checkpoints are chosen for comprehension and feasibility, never for the behavioural effect.
2. **Behaviour**, using both matching designs and reporting resource and event-history
   confounds explicitly.
3. **Representation**, discovered on discovery data and validated across scenario groups,
   identities, templates, answer mappings and generic-equality controls.
4. **Causal influence**, using reciprocal patches, scalar replacement and dose-controlled
   steering, compared with no-op, norm-matched random and related-direction controls.
5. **Confirmation**, with candidates and statistical choices frozen before independent
   confirmation and replication.

The study is currently between steps 1 and 2: comprehension has been measured and its
targets were not all met. See [results](results.md) and the [roadmap](roadmap.md).
