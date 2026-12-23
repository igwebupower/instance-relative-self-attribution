# Contributing

Bug reports, replication attempts and critiques of the design are welcome as
[issues](https://github.com/igwebupower/instance-relative-self-attribution/issues).
For a larger change, open an issue first.

## Checks

CI runs these on every pull request:

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

If you change scenario generation, the dataset checksums in
[`configs/experiments/SHA256SUMS`](configs/experiments/SHA256SUMS) will no longer match.
That needs a new schema version and a decision-log entry, not only new checksums.

## Research standards

- Record design decisions in the [decision log](docs/decision_log.md) before the data they
  affect are scored. Label post-hoc changes as post hoc.
- Do not change hypotheses or analyses to fit observed outcomes.
- Report null results, failed runs and unmet criteria in [results](docs/results.md).
- Keep ground truth out of model inputs, and keep all variants of a base scenario in one split.
- Do not score the `held_out` or `confirmation` splits before the protocol is frozen.
- Never commit or post the private confirmation seed, or data generated from it, before the
  results are published.
- Label mock output and pipeline checks as such. They are never evidence.
- Do not commit credentials, model weights or anything under `artifacts/`.
