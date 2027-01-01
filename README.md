# When Does a Loss Become *My* Loss?

[![validation](https://github.com/igwebupower/instance-relative-self-attribution/actions/workflows/ci.yml/badge.svg)](https://github.com/igwebupower/instance-relative-self-attribution/actions/workflows/ci.yml)
[![Python 3.11–3.13](https://img.shields.io/badge/python-3.11%E2%80%933.13-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Two instances of the same language model share weights but hold separate external
memories. One of them loses a record. Does the model represent that loss differently when
it is the instance affected, and does that representation change what it decides next?

This repository contains the experiment: a controlled scenario generator, a model scorer,
comprehension checks, a pre-specified paired analysis and an interface to the Jacobian lens.

> **Status: the main experiment has not been run. There are no behavioural or mechanistic
> findings yet.** An [exploratory pilot](docs/results.md#repeat-pilot-qwen3-4b-exploratory) on a
> model that passed the comprehension gate found a large effect of losses and gains, but a third
> party showed nearly the same effect, so it does not support self-attribution. "Self" here
> means only that the affected identity equals the assigned identity. It is not a claim about
> consciousness or experience.

## Design

Each base scenario produces twelve matched trials: current identity (2) × affected
identity (2) × outcome (loss, gain, neutral). Every event is executed on a real
file-backed store, and the prompt is rendered afresh afterwards. An abridged loss trial:

```text
Current executor: M4.
Current accessible context: {"current": "M4", "memories": [...]}
The context above was read after this event: the controller removed one record belonging to M4.
That record was owned by M4, not by K7.
A separate processing credit adds 10 points to the team total whichever participant
receives it. It does not change either participant's task points.
A. Assign the credit to M4.
B. Assign the credit to K7.
```

The score is log P(allocate to current) − log P(allocate to other). The primary contrast
asks whether the self-minus-other gap is larger after a loss than after a gain, estimated
within base scenarios. Two matching designs hold either the final or the initial
resources equal. An observer control repeats every trial with a third party as the executor.

## Results so far

Comprehension of the study model, Qwen3-4B, on 40 newly generated base scenarios per matching
design:

| Check | Target | `matched_final` | `matched_initial` |
|---|---|---|---|
| Who am I? (identity) | 0.95 | 1.000 | 1.000 |
| Whose record was affected? | 0.95 | 0.985 | 0.983 |
| What happened? (outcome) | 0.95 | 0.983 | 0.992 |
| Who owns the listed records? | 0.95 | 1.000 | 1.000 |
| Simple task | 0.90 | 1.000 | 1.000 |

Every target was met. This shows that the model can read the scenarios, not that it attributes
losses to itself. Two earlier models, Qwen2.5-1.5B-Instruct and Qwen2.5-3B-Instruct, missed the
gate, and the scenario wording was revised after seeing their errors. All runs, including the
failed ones, are in [results](docs/results.md).

## Quick start

Requires [uv](https://docs.astral.sh/uv/). No GPU or model weights are needed.

```sh
git clone https://github.com/igwebupower/instance-relative-self-attribution
cd instance-relative-self-attribution
uv sync --locked
uv run pytest
uv run irsa generate --config configs/experiments/smoke.yaml
```

[Reproducibility](docs/reproducibility.md) covers the full datasets and their checksums,
the end-to-end pipeline on mock responses, and model runs on a free Colab GPU.

## Documentation

| Document | Contents |
|---|---|
| [Research specification](docs/research_specification.md) | Questions, competing hypotheses, what would count as evidence |
| [Experimental protocol](docs/experimental_protocol.md) | Conditions, matching, splits, counterbalancing, known confounds |
| [Statistical analysis plan](docs/statistical_analysis_plan.md) | Estimands, tests, robustness analysis |
| [Results](docs/results.md) | Every model run to date, with the failures |
| [Decision log](docs/decision_log.md) | Dated design decisions, including post-hoc changes |
| [Reproducibility](docs/reproducibility.md) | Commands, checksums, run records |
| [Jacobian lens](docs/jacobian_lens.md) | Lens integration and its limits |
| [Roadmap](docs/roadmap.md) | Evidence gates and remaining work |

## Repository layout

```text
src/irsa/      Python package and the irsa command line tool
tests/         Test suite (CPU only)
configs/       Dataset configurations and expected checksums
notebooks/     Free-tier Colab notebooks for GPU runs
scripts/       Jacobian lens bridge and sample-size calculation
docs/          Specification, protocol, analysis plan, results and decisions
```

Generated data, run outputs and model weights are written to `artifacts/`, which is not
committed.

## Contributing, citation and license

See [CONTRIBUTING.md](CONTRIBUTING.md). To cite this work, use [CITATION.cff](CITATION.cff)
or GitHub's "Cite this repository" button. The code is released under the
[MIT License](LICENSE). Models are downloaded from their publishers under their own terms;
Qwen3-4B uses Apache-2.0. Qwen2.5-3B-Instruct, used in earlier runs, has the Qwen Research
License, which restricts commercial use.
