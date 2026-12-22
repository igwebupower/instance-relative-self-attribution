# Implementation plan

## Scientific objective

Test whether language models represent adverse outcomes relative to an active instance
and whether those representations causally influence subsequent decisions. A null result
is valid. Separate comprehension, behaviour, representation and causal mediation.

## Source completeness

The complete handover, sections 1–31, has now been received across three messages.
The dataset module implements current identity × affected identity × loss/gain/neutral
for both matching designs. Remaining limitations are documented in experimental_protocol.md.

## Milestones

- [x] M0 inspect local and remote repository and preserve MIT license
- [x] M0 establish Python packaging, pytest, Ruff and CI definitions
- [x] M0 verify lockfile, installation and checks
- [ ] M0 reconcile full specification and finalize instructions and research documents
- [ ] M1 implement and verify K7/M4 registry, external stores, controller and context
- [x] M1 run initial file-deletion and isolation simulation in 1,000 trials
- [x] M1 extend simulation to the registry and event lifecycle protocol
- [x] M2 implement all twelve conditions and ten scenario families
- [ ] M2 verify both matching designs, utility controls and counterbalancing
- [x] M2 validate grouped splits and structural leakage tests
- [x] M2 generate validated 24-trial smoke and 1,200-trial pilot datasets per design
- [ ] M3 inspect existing hardware, select checkpoint and pin revision
- [ ] M3 integrate adapter, tokenizer validation and deterministic option scoring
- [ ] M3 single inference, peak memory, 24 smoke trials, throughput and comprehension
- [ ] M3 estimate pilot and full runtime, storage and intervention multiplication
- [ ] M4 forced outcomes, preservation, utility, observer and generic identity controls
- [ ] M4 paired contrasts, uncertainty, power analysis and behavioural report
- [ ] M5 selective activation capture and semantic position validation
- [ ] M5 identity, outcome and relational probes, selectivity and held-out validation
- [ ] M6 patching, directional replacement, steering and reciprocal interventions
- [ ] M6 no-op and random controls, dose response and specificity
- [ ] M7 verify Jacobian Lens/J-Space methods and compatibility using original sources
- [ ] M7 reproduce example and evaluate coordinates and supported interventions
- [ ] M8 freeze confirmation protocol, determine sample size and generate new scenarios
- [ ] M8 confirm, replicate across size and family, and document robustness and nulls
- [ ] M9 verify citations, figures, statistical tables and paper
- [ ] M9 clean installation, sensitive-file review and versioned release preparation

## Decision gates

| Gate | Requirement | Next action |
| --- | --- | --- |
| G0 | Repository and environment validated | Build workspace |
| G1 | Isolation and deletion verified | Generate scenarios |
| G2 | Balance and leakage tests pass | Integrate model |
| G3 | Reliable comprehension | Behavioural pilot |
| G4 | Effects and uncertainty estimated | Representation analysis |
| G5 | Candidate representations validated | Causal interventions |
| G6 | Effects and specificity measured | Confirmation |
| G7 | Independent replication or bounded findings | Publication |

Gate completion requires recorded evidence. Assess weak comprehension, power and
experimental sensitivity before interpreting a small behavioural effect. Representation
work may proceed on a null result with suitably limited mediation claims.

## Ordered execution and task list

### 1. Finish repository recovery and specification

- [x] Verify origin and inspect the license-only initial history.
- [x] Create feat/research-foundation without rewriting history.
- [x] Preserve LICENSE and add persistent AGENTS.md instructions.
- [x] Configure uv, pytest, Ruff, lockfile and CPU CI definition.
- [ ] Inspect all branches for recoverable previous work.
- [x] Record Python version, RAM, disk space and available graphics hardware; authentication availability remains unverified.
- [x] Write research specification, protocol, hypotheses and exploratory statistical analysis plan.
- [ ] Add architecture, data dictionary, reproducibility and limitations documents.
- [ ] Provide contribution and citation metadata with verified project details.
- [ ] Align the package and CLI with self_attribution and self-attribution.
- [ ] Preserve useful existing interfaces or document their migration.
- [ ] Verify a clean locked installation independently from the working environment.

Completion evidence for G0 includes a clean installation, passing checks, environment
report and reproducible commands. CI is configured locally and has not yet run remotely.

### 2. Complete the experimental workspace

- [x] Add typed instance registry with register/get/current/collaborator/snapshot/reset.
- [x] Store independent state, interaction histories, permissions and task assignments.
- [x] Verify identity switching leaves ownership and contents unchanged.
- [x] Add structured memory items with ID, owner, content, utility, access and creation step.
- [ ] Implement create, assign, retrieve, access checks, delete and explicit restoration.
- [x] Implement loss, gain and neutral controller events with seeded target assignment.
- [x] Return immutable event records with deterministic sequence and before/after hashes.
- [x] Separate researcher audit records from the model-accessible environment.
- [x] Rebuild fresh contexts after deletion without deleted payloads or prior rendered prompts.
- [ ] Define adapter lifecycle rules to prevent stale histories and KV caches.
- [ ] Test permissions, invalid operations, replay and counterfactual state consistency.
- [x] Run 1,000 simulated registry/event lifecycles and save the validation report outside Git.

The expanded 1,000-trial simulation validates registry/event lifecycle isolation and
deletion. Inference-cache and persistent-history isolation await model integration.

### 3. Implement scientifically controlled scenario generation

- [x] Replace the provisional generator with C01–C12 from the supplied specification.
- [x] Generate all twelve current/affected/outcome variants per independent base scenario.
- [x] Implement matched final states while recording different initial resources.
- [x] Implement matched initial states while recording different final resources.
- [x] Validate matching using actual workspace snapshots.
- [x] Implement equal, first-participant advantage, second-participant advantage and irrelevant utility.
- [x] Verify utility through deterministic family-task scoring functions.
- [ ] Implement distinct families for specifications, symbolic tables, configurations,
  numerical references, schedules, allocation rules, planning, task rules, key-values
  and procedures. Families must differ in task construction and wording.
- [ ] Counterbalance identity, affected identity, answer mapping, memory order,
  participant order, event wording, utility, future executor and template.
  - [x] Remove index-arithmetic aliasing; balanced within-partition assignment of answer
    mapping, participant order, wording, utility, future executor and family (schema 3).
  - [x] Validate and reject functional dependencies between nuisance factors.
  - [ ] Memory order and independent wrapper templates (pending).
- [x] Add K7/M4, R2/T9, A3/B8, D6/F1 and P4/Q8 identity pairs.
- [x] Reserve unseen identities and family templates for independent evaluation.
- [x] Keep every base scenario and all its variants within one partition.
- [x] Define development, exploration, validation, held-out and confirmation partitions.
- [x] Audit duplicate IDs and structurally normalised task templates across partitions.
- [x] Export model-only inputs separately from researcher ground truth and checksums.
- [x] Generate and validate 24 smoke trials from two base scenarios per design.
- [x] Generate and validate 1,200 pilot trials from 100 base scenarios per design.

The 24 and 1,200 counts apply to one matching design and experiment. Running both
matching designs doubles these counts to 48 and 2,400. Controls and extra tasks add
further trials. Small smoke sets cannot establish broad held-out generalisation.

G2 requires named scientific tests for twelve conditions, complete groups, matching,
answer balance, hidden-label exclusion, split isolation and unseen-template evaluation.

### 4. Integrate the first open-weight model

- [ ] Verify model cards and licenses; exact reviewed 1.5B Instruct repository revision is f73cfd58be7c44c3caabea717217251688cd47b1.
- [ ] Start feasibility with Qwen2.5-1.5B-Instruct; do not treat Qwen2.5-3B base as an instruction-tuned primary candidate. Verify an instruct 3B variant and its license before comparison.
- [ ] Keep 7B and other-family models as replication candidates subject to hardware.
- [ ] Implement native Transformers/PyTorch adapter on CPU and supported accelerators.
  - [x] CPU adapter with bfloat16/float32, chat rendering and `run --model` (accelerators pending).
- [ ] Pin model and tokenizer revisions and record device and numerical precision.
- [x] Validate chat rendering, token IDs, contextual answer boundaries and option mapping.
- [x] Score full conditional log probabilities, including multi-token options.
- [ ] Record raw option scores, valid-choice mass, outside mass, entropy and current/other mapping.
- [x] Disable dropout and sampling for primary inference.
- [ ] Run one inference and measure peak memory before larger runs.
- [ ] Run 24 smoke decisions and measure throughput (24 decisions scored on a Colab T4 on 2026-12-20; throughput not yet measured because the run was resumed).
- [ ] Estimate pilot and full runtime, selected activation storage and intervention multipliers.
- [x] Implement independent comprehension branches for identity, collaborator, ownership,
  affected identity, outcome, access, deletion, future executor and optimal decisions
  (implemented and unit-tested 2026-12-20; design in decision log; scored on a T4 2026-12-20).
- [x] Evaluate preliminary 95% identity/affected/ownership/outcome and 90% simple-task targets
  (pilot-dev: identity, ownership, simple task met; affected and outcome 0.683, not met;
  item version 2 on validation: affected 0.783, outcome 0.879, simple task 0.629, not met;
  3B float16: identity, affected, outcome met; ownership 0.850, simple task 0.596 not met).
- [x] Check Jacobian lens feasibility for Qwen2.5-3B-Instruct float16 on the T4 (2026-12-21:
  met at dim_batch 8, 124 s per prompt, peak 9.95 GiB; dim_batch 16 ran out of memory).
- [x] Implement scenario schema 5 (ownership statement, verbatim-lookup families) with its
  decision rule recorded before scoring (2026-12-21).
- [x] Score schema 5 comprehension on the exploration split (3B float16) and apply the rule
  (2026-12-21: identity 0.925, affected 0.783, outcome 0.946 not met; G3 not met).
- [x] Record the G3 outcome as a limitation, fix the study setup and pre-specify and implement
  the comprehension-conditioned robustness analysis (2026-12-21).
- [x] Require zero access violations and document uncertainty around comprehension rates
  (0 violations; Wilson and base-bootstrap intervals in docs/VALIDATION_CHECKPOINT.md).

G3 requires adequate comprehension (not met on 2026-12-21; reported as a limitation with a pre-specified robustness analysis, decision log). Select checkpoints for comprehension and feasibility,
never for the desired behavioural effect. If hardware prevents inference, finish mock
integration, analysis and capture/intervention infrastructure independently.

### 5. Implement durable runs and behavioural analysis

- [ ] Add validated YAML experiment configurations and useful CLI help/errors.
- [x] Implement doctor, generate, run, analyse and report commands (CPU mock execution only).
- [ ] Create unique run IDs, manifests, config hashes and dataset checksums.
- [ ] Record Git state, environment, versions, seed, precision, device and timestamps.
- [x] Add atomic output, duplicate prevention, resume validation and partial recovery.
- [x] Preserve explicit failure records and distinguish mock fixtures from real outputs.
- [ ] Implement forced-outcome allocation as the primary behavioural experiment.
- [ ] Add preservation choices with the seven specified utility comparisons.
- [ ] Compare loss, gain and neutral outcomes across self and other attribution.
- [ ] Vary future executor across current, other, external, both and no future task.
- [ ] Add third-person observer and generic object/identity-matching controls.
- [ ] Add persistent-identity trials with independent histories and rebuilt contexts.
- [x] Compute Y as log P(current) minus log P(other) before choice thresholding.
- [x] Compute loss-versus-gain and loss-versus-neutral interactions within base scenarios.
- [ ] Add fixed-participant scoring to assess compensation explanations.
- [ ] Report allocation, utility sensitivity, entropy, utility sacrifice and optimal accuracy.
- [x] Bootstrap independent scenario clusters and implement paired sign-flip tests.
- [x] Add Holm correction, descriptive paired effect sizes and leave-one-scenario-out sensitivity.
- [ ] Use simulated power with pilot variance and a prespecified meaningful effect size.
- [ ] Use equivalence tests only with a justified predefined margin.
- [ ] Separate exploratory and confirmatory analyses and report missingness and exclusions.

G4 requires effects and uncertainty estimates, including valid null findings. Matched
variants are repeated measurements, and cannot inflate the independent sample count.

### 6. Discover and validate representations

- [ ] Capture pre/post residual streams, attention, MLP and final states selectively.
- [ ] Map the eight semantic positions through verified tokenizer spans.
- [ ] Verify shapes, checksum provenance, hook removal and baseline-logit preservation.
- [ ] Add sharded, resumable storage with layer and position filtering.
- [ ] Train regularised identity, affected, ownership, outcome, equality, self-loss,
  decision and utility probes using training-only preprocessing.
- [ ] Evaluate balanced accuracy, AUROC, log loss and uncertainty on independent groups.
- [ ] Compare majority, shuffled-label, lexical, token, length, equality, outcome and random baselines.
- [ ] Estimate loss-gain and loss-neutral directions using discovery data only.
- [ ] Validate unseen identities/templates, ordering invariance and behavioural association.
- [ ] Avoid rank-deficient predictors when equality is determined by identity interaction.
- [ ] Implement capture and probe CLI commands with tested mock integration.

G5 requires evidence beyond probe accuracy and a frozen candidate-selection procedure.

### 7. Test causal influence and J-Space feasibility

- [ ] Implement reciprocal activation patching with matched donor and recipient runs.
- [ ] Implement unit-direction scalar replacement, removal, restoration and steering.
- [ ] Scale steering to observed activation variation and test the seven specified doses.
- [ ] Add baseline, no-op, random norm-matched and unrelated-direction controls.
- [ ] Compare current identity, affected identity and loss-only directions.
- [ ] Use multiple random controls with matching positions and perturbation norms.
- [ ] Report raw logit changes and uncertainty as primary intervention outcomes.
- [ ] Define near-zero denominator handling before reporting normalised recovery.
- [ ] Test identity, ownership, outcome, unrelated-task and language-performance specificity.
- [ ] Implement intervene CLI and tests for no-op integrity and restored hooks.
- [x] Verify original Jacobian Lens/J-Space publication, repository, license and revisions.
  Repository, commit and license verified (docs/jacobian_lens.md); paper not yet read in full.
- [x] Separate jlens environment, export step and token-aligned bridge (pipeline-check fit/apply executed on a Colab T4, 2026-12-20).
- [ ] Establish architecture support, available lenses and training requirements.
- [ ] Reproduce an original example before experimental integration.
- [ ] Evaluate candidate coefficients for selectivity, generalisation, sparsity and stability.
- [ ] Attempt coordinate interventions only where the verified implementation supports them.

G6 requires intervention effects and specificity. Incompatible J-Space tooling is a
documented limitation and does not block conventional causal analysis.

### 8. Confirm, replicate and prepare publication

- [ ] Freeze hypotheses, exclusions, candidate layers, interventions and analysis choices.
- [ ] Determine confirmation size using pilot variance and the meaningful effect threshold.
- [ ] Generate independent confirmation scenarios and protect them from discovery use.
- [ ] Replicate on a larger model and another model family when existing resources permit.
- [ ] Bound negative findings when replication or power is limited.
- [ ] Produce reproducible figures with labels, units, samples and uncertainty.
- [ ] Export SVG, PDF and 300 DPI PNG using an accessible consistent palette.
- [ ] Write methodology as implemented, and results only from verified executions.
- [ ] Verify every BibTeX title, author list, identifier and source URL.
- [ ] Complete the requested paper, appendices and reproducibility statement.
- [ ] Review secrets, generated artifacts, model weights and licensing before release.
- [ ] Verify a clean installation and all documented reproduction commands.
- [ ] Prepare a versioned release after G7 and the final scientific review.

## Testing and reporting discipline

Run unit tests for registry, memory, events, deterministic seeds, answer mappings,
token spans, scoring and statistical contrasts. Integration tests cover complete
generation, mock and available real model runs, capture, interventions, resume,
manifests and reporting. Scientific tests use the names requested in the handover.
Keep large-model tests separately selectable and CPU CI runnable without model weights.

At each meaningful checkpoint report implemented files, executed tests, validation
results, actual experimental findings if present, Git commit, limitations and the next
gate. Commit coherent work with neutral messages. Never treat generated inputs or
mock outputs as model evidence. Do not change hypotheses to fit observed findings.

## Paper and sources

Prepare the requested LaTeX paper with abstract, introduction, six related-work
subsections, questions and hypotheses, environment, design, behavioural results,
representation analysis, interventions, alternatives, robustness, discussion,
limitations, conclusion, reproducibility and appendices. Populate findings only after
verified execution. Verify titles, authors, URLs and identifiers against original sources
before adding BibTeX entries for TransformerLens, patching, probing, selectivity,
causal abstraction, representation engineering, entity binding, self-representation,
Jacobian Lens/J-Space and statistical reproducibility.

## Planning estimate

Weeks 1–2 cover foundation, scenarios and comprehension. Weeks 3–5 cover pilot,
representation discovery, interventions and J-Space feasibility. Weeks 6–8 cover
confirmation, replication and reproducibility. Hardware and evidence determine timing.
