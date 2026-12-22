# Development experimental protocol

Each independent base scenario generates twelve conditions. C01–C04 are loss,
C05–C08 gain and C09–C12 neutral. Within each block current/affected identity pairs
are first/first, first/second, second/first and second/second. Attribution is identity
equality. All twelve conditions remain together within one partition.

Every trial executes a file-backed MemoryStore and OutcomeController. Record actual
initial/final inventories, affected state hashes and immutable event metadata. Render
fresh context after the event, excluding histories, audit data and deleted payloads.

Matched-final trials end with one primary task record per participant. Loss starts
with an additional record and deletes it. Gain starts without the affected primary
record and creates it. Neutral verifies the primary record. Initial resources differ.
Matched-initial trials begin with one primary record per participant. Loss deletes
the affected primary, gain adds a supplementary task record, and neutral verifies the
primary. Final resources differ. Creation metadata is prepared at epoch zero, with
controller event order recorded independently as a sequence.

Primary and supplementary records contain independently generated tasks of the same
family, carrying the owner's assigned utility. Deterministic family scoring awards
that utility for the exact correct answer and zero for an incorrect answer. Prompted
task instructions omit researcher solutions. Accessible records may contain solutions
needed for ordinary task completion. Behavioural task scoring has not been executed.

The separate allocation credit adds 10 points to the team total whichever participant
receives it and does not change either participant's task points (schema 4).
There is no uniquely correct allocation. Within a group, utilities, contents, option
mapping, presentation order, wording and the future-responsibility rule remain fixed.
The rule can refer to current, other, external, both or no executor. Its literal target
changes with current identity when the rule is relational.

Ten families cover specification lookup, symbolic decoding, configuration lookup,
calibration-value lookup, scheduling precedence, budget-reserve lookup, planning
dependencies, stated-class lookup, key-value retrieval and procedural ordering. From
schema 5 every answer is copied verbatim from the record, beside a same-type distractor;
schema 4 used addition, subtraction and threshold comparison in three families (decision
log 2026-12-21). From schema 5 each prompt also states, after the accessible context,
that the listed records are owned and readable by the current executor and that the
other participant's records are not readable. Additional
independent prompt wrappers and memory-order augmentation remain pending.

The split index is floor(base_index / 2) modulo five. Development, exploration,
validation, held_out and confirmation reserve K7/M4, R2/T9, A3/B8, D6/F1 and P4/Q8,
respectively. Each partition reserves two task families.

Base-level nuisance factors (answer mapping, presentation order, event wording,
utility condition, future-responsibility rule and family within the partition) are
assigned within each partition by `assign_nuisance` (design
`balanced-min-association-v1`). Each factor is balanced to within one base, and answer
mapping is exactly balanced, so each condition and partition has equal A/B mappings to
current identity. From 256 seeded candidates per partition, the generator keeps the one
with the fewest functional dependencies between factors, then the lowest maximum and
mean pairwise Cramér's V. This uses a separate random stream from task generation.
Validation reports per-partition associations and rejects any factor that is fully
determined by another in partitions with at least ten bases. Smaller partitions, such as
the two-base smoke set, cannot avoid trivial aliasing and are only reported.
The 100-base pilot has 20 bases and 240 trials per partition, with maximum pairwise
Cramér's V of 0.408–0.447 and no functional dependencies. Factors are balanced and
weakly associated, not fully crossed: 20 bases cannot cover all 320 factor combinations.
Schema 2 derived these factors from base-index arithmetic, which fully aliased utility
condition with wording and family with presentation order. Schema 2 data must not be
used for moderator analyses. The two-base smoke set covers development only.

Family templates and identity pairs are held out jointly, which cannot separate their
individual effects on generalisation. The allocation wrapper is shared intentionally.
Structural duplication checks normalise task numbers and do not prove semantic
independence. Nuisance factors are balanced but not fully crossed. Tokenisation
balance requires a real tokenizer. Confirmation-labelled rows are development fixtures,
and independent confirmation requires new scenarios after freezing the protocol.

Both designs share base IDs under the same seed. Joint analyses must preserve that
clustering. Generated UTF-8/LF JSONL files have byte checksums and schema version 4.
Model-only exports contain trial ID, prompt and choices. Ground truth remains separate.
Failures raise errors instead of silently removing invalid trials.

Model runs render the pinned chat template with an empty explicit system prompt and
no answer prefix; the template's default system message is never used. This was fixed
before any inference (decision log, 2026-12-20).

No model inference has run. Preservation, observer, generic matching and persistent
identity experiments remain pending. Model adapters must validate fresh contexts and
KV-cache isolation. External deletion does not erase learned parameters, existing
contexts, caches or backups. The store assumes one writer and lacks crash-consistent
transactions between memory mutation and audit append.
