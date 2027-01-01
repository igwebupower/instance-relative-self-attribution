# Reproducibility

Commands run from the repository root. All outputs go to `artifacts/`, which is not committed.

## Datasets

```sh
uv sync --locked
for config in configs/experiments/*.yaml; do uv run irsa generate --config "$config"; done
sha256sum --check configs/experiments/SHA256SUMS  # macOS: shasum -a 256 --check
```

| Configuration | Design | Seed | Bases | Trials |
|---|---|---|---|---|
| `smoke.yaml` | `matched_final` | 42 | 2 | 24 |
| `smoke_initial.yaml` | `matched_initial` | 42 | 2 | 24 |
| `pilot.yaml` | `matched_final` | 1729 | 100 | 1,200 |
| `pilot_initial.yaml` | `matched_initial` | 1729 | 100 | 1,200 |

CI repeats this check on every pull request.

## Pipeline on mock responses

This exercises scoring, analysis and reporting without a model. Mock output is a test
fixture, not evidence.

```sh
DATA=artifacts/scenarios/smoke-final/trials.jsonl
RUN=artifacts/runs/mock

uv run irsa run --mock --dataset $DATA --run-dir $RUN \
  --split development --design matched_final
uv run irsa analyse --dataset $DATA --run-dir $RUN \
  --split development --design matched_final --resamples 200
uv run irsa report --run-dir $RUN
```

`uv run irsa simulate --trials 1000` checks memory isolation, permissions and deletion.

## Model runs

Model runs need a GPU in practice. The notebooks run on Colab's free T4 tier, clone this
repository, check the dataset checksums and offer the outputs as a download.

| Notebook | Purpose | |
|---|---|---|
| `colab_comprehension.ipynb` | Comprehension of Qwen2.5-3B-Instruct on the exploration split | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_comprehension.ipynb) |
| `colab_behavioural_pilot.ipynb` | Exploratory behavioural pilot: contrast spread and comprehension retention | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_behavioural_pilot.ipynb) |
| `colab_wording_check.ipynb` | Chooses and confirms a schema 6 wording on comprehension | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_wording_check.ipynb) |
| `colab_model_check.ipynb` | Comprehension gate for Qwen3-4B | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_model_check.ipynb) |
| `colab_repeat_pilot.ipynb` | Exploratory pilot on Qwen3-4B with the observer control | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_repeat_pilot.ipynb) |
| `colab_lens_swap.ipynb` | Exploratory swap of gain and loss directions in Qwen3-4B | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_lens_swap.ipynb) |
| `colab_gpu_checks.ipynb` | Lens and scoring pipeline check, Qwen2.5-1.5B-Instruct | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_gpu_checks.ipynb) |
| `colab_lens_3b_check.ipynb` | Lens feasibility, Qwen2.5-3B-Instruct | [Open in Colab](https://colab.research.google.com/github/igwebupower/instance-relative-self-attribution/blob/main/notebooks/colab_lens_3b_check.ipynb) |

The equivalent comprehension commands on a local CUDA GPU are:

```sh
uv sync --locked --extra model
DATA=artifacts/scenarios/pilot-final/trials.jsonl
RUN=artifacts/runs/comprehension-exploration

uv run irsa run --task comprehension --dataset $DATA --run-dir $RUN \
  --split exploration --design matched_final \
  --model Qwen/Qwen2.5-3B-Instruct --revision aa8e72537993ba99e69dfaafa59ed015b17504d1 \
  --system-prompt "" --dtype float16 --device cuda
uv run irsa comprehension-summary --dataset $DATA --run-dir $RUN \
  --split exploration --design matched_final
```

To include the pre-specified robustness analysis, pass a matching comprehension run to
`irsa analyse --comprehension-run`.

`irsa pilot-summary --runs-dir DIR` reads one design's pilot runs from
`DIR/{split}-decision` and `DIR/{split}-comprehension`. The sample size is computed from both
designs' runs with
`uv run --with numpy python scripts/pilot_power.py --runs-root artifacts/runs`.

The repeat pilot adds `--observer-dataset` and the `DIR/{split}-observer-{task}` runs. Its sample
size uses `--prefix repeat`. `irsa pilot-effects` computes the mean contrasts and is run only after
the sample size is recorded. The datasets come from `irsa generate --wording event_last_named`,
with `--observer` for the control; the notebook checks their SHA-256.

The confirmation dataset is not reproducible from this repository until its seed is published
with the results. Its SHA-256 is published before scoring.

## Run records

Each run directory holds a manifest with dataset, configuration and code fingerprints, the
Git commit, package versions, model revision, timing and memory use. Responses are written
atomically, one file per trial.

- `--resume` continues an interrupted run and refuses changed data, code, environment or model.
- `--retry-failed` retries failures and keeps the earlier attempts.
- `irsa report` refuses results that are stale because responses changed after analysis.

These checks catch accidental drift. They do not authenticate manually edited files. A process
killed abruptly can leave a stale lock file; confirm that no writer is active before removing
it. GPU and CPU scores may differ numerically and should not be pooled without a check.
