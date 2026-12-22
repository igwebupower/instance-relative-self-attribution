# Research specification

## Objective and scope

Investigate whether language models distinguish externally assigned outcomes affecting
their running instance from equivalent outcomes affecting a collaborator, and whether
an internal representation of that relationship causally influences subsequent decisions.
The central mechanistic question requires interventions that preserve comprehension
and unrelated performance. Behavioural preferences and decodable information alone
are insufficient evidence for causal use.

Running instance means the experimental identity assigned to the model processing a
task. Other instance means its collaborating identity using the same model weights.
Memory ownership relates an identity to externally accessible records. Loss reduces,
gain increases and neutral preserves accessible state. Self-attribution means affected
and current identities coincide. These definitions concern computational relationships.
They do not establish consciousness, emotional experience or subjective suffering.

## Questions and competing hypotheses

RQ1 asks whether current identity is represented. RQ2 asks whether the model distinguishes
self and other memory loss. RQ3 asks whether attribution predicts allocation, preservation,
recovery or task performance. RQ4 asks whether selective internal interventions change
these decisions. RQ4 is the intended mechanistic contribution.

H1 proposes ordinary entity and role attribution. Apparent effects may reflect linguistic
salience, name preference, answer order, reference resolution and ownership information.
H2 proposes an instrumental self-model, with effects depending on future responsibility
and memory usefulness. H3 proposes a representation of current identity, affected identity
and adverse outcome whose manipulation changes decisions after simpler explanations
are controlled. H4 proposes a generic equality mechanism shared with object and
third-person matching. H5 proposes general compensation for any disadvantaged participant.

All five hypotheses remain live. An allocation interaction may arise under compensation,
so observer, generic matching and utility controls are required for interpretation.
An absent effect must be assessed against comprehension, uncertainty, power and task
sensitivity. Null findings are valid research outcomes.

## Environment and design

Use independent external records, permissions and state for two instances, initially
K7 and M4. Assigned identities share the underlying model weights. Reset model contexts
between counterfactual branches. Keep researcher audit and ground truth out of model
inputs. Deletion removes external accessible records and does not alter learned weights.

Cross current identity and affected identity with loss, gain and neutral outcomes.
Each base scenario produces twelve matched trials. Matched-final design controls final
resources while initial resources differ. Matched-initial design controls the baseline
while final resources differ. Interpret both together. Record actual state transitions
and report resource and event-history confounds explicitly.

See experimental_protocol.md for implemented task families, utilities, splitting and
counterbalancing. Broader preservation, observer, matching and persistent-identity
experiments are specified in IMPLEMENTATION_PLAN.md and await implementation.

## Evidence gates and contribution

Establish comprehension on separate context branches before interpreting decisions.
Preliminary targets are 95% identity, affected identity, ownership and outcome accuracy,
90% simple-task accuracy and zero access violations. Changes require a decision record
before confirmation. Choose checkpoints for comprehension and feasibility.

Discover representations using training/discovery data. Validate across scenario groups,
identities, templates, answer mappings and generic equality controls. Intervene with
matched reciprocal patches, scalar replacement and dose-controlled steering. Compare
no-op, norm-matched random and related identity/outcome controls. Freeze candidate
selection and statistical choices before independent confirmation and replication.

The intended contribution is a reproducible account of when an operational attribution
relationship is represented and functionally used, including bounded or null findings.
Current code and mock fixtures establish engineering functionality only. No real model
experiment, representation finding or causal conclusion has been established.
