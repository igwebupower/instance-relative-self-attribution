# Project instructions

Read this file, docs/IMPLEMENTATION_PLAN.md and docs/PROJECT_STATUS.md at session start.
Inspect the working tree, recent commits and relevant tests before changing code.

Investigate whether instance-relative adverse outcomes are represented in language
models and whether those representations causally influence subsequent decisions.
Preserve null findings and failures. Never adapt hypotheses to observed outcomes.

Use type annotations, deterministic seeds, explicit errors and configuration-driven
experiments. Separate model inputs from ground truth. Validate matched states,
ownership, identity and answer balance, group isolation and memory deletion.
Keep generated artifacts under artifacts/, outside Git history. Never commit secrets
or model weights. Preserve LICENSE. Use neutral public documentation and commit language.

Use existing authorised hardware. Do not provision paid resources or incur external
costs without explicit approval. Continue CPU infrastructure when GPU work is unavailable.
Report implemented code, tested code, generated inputs, executed model experiments,
empirical findings and proposals separately. Results sections require verified runs.

At session end run relevant tests and Ruff, review changes, update status and milestone
checkboxes, record decisions and verified commands, and commit coherent completed work.
Do not push or publish without authorization. Missing scientific requirements must be
obtained before claiming faithful implementation of the experiment.
