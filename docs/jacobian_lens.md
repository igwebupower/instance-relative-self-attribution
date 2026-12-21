# Jacobian lens integration

## Source (verified 2026-12-20)

- Repository: https://github.com/anthropics/jacobian-lens, commit
  581d398613e5602a5af361e1c34d3a92ea82ba8e ("Initial release", 2026-07-01).
- License: Apache-2.0 (code and the synthetic prompt sets under `data/`).
- Paper: "Verbalizable Representations Form a Global Workspace in Language Models",
  https://transformer-circuits.pub/2026/workspace/index.html. Not yet read in full for
  this project; method claims below come from the repository README and docstrings.
- Status: reference implementation, not maintained.
- Method: `lens_l(h) = unembed(J_l @ h)`, where `J_l = E[dh_final / dh_l]` is averaged
  over prompts, source positions and later target positions of a generic web-text corpus.
  Positions before index 16 and the final position are excluded from the average.

## Environment separation (option A)

jlens pins transformers 5.9.0 and torch 2.12.0; this project pins transformers <5
(4.57.6) and torch 2.15.0. The lens therefore runs in the clone's own locked
environment, and this project communicates with it only through files:

1. This project: `self-attribution export-lens-inputs` writes `lens_inputs.jsonl` and
   `manifest.json` under `artifacts/lens/`. Each record holds the chat-rendered text
   (explicit system prompt), the exact token IDs used by the scorer, option token IDs
   and named positions. Condition labels and ground truth are not exported.
2. jlens environment: `scripts/jlens_bridge.py fit` fits a lens on a corpus;
   `scripts/jlens_bridge.py apply` reads the export, re-tokenizes each text with the
   jlens environment's tokenizer, and stops if any token ID differs from the export.
   It records top-k lens readouts and option log probabilities per layer and position.
3. Analyses rejoin readouts to ground truth on `trial_id` inside this project.

Setup and commands (the clone lives beside this repository):

```sh
cd ../Jacobian/jacobian-lens && uv sync --locked --extra dev && uv run pytest -q
cd ../../instance-relative-self-attribution
uv run self-attribution export-lens-inputs --dataset artifacts/scenarios/smoke-final/trials.jsonl --model Qwen/Qwen2.5-0.5B-Instruct --revision 7ae557604adf67be50417f59c2c2f167def9a775 --system-prompt "" --split development --design matched_final --output artifacts/lens/smoke-final-0p5b
uv run --project ../Jacobian/jacobian-lens python scripts/jlens_bridge.py fit --model Qwen/Qwen2.5-0.5B-Instruct --revision 7ae557604adf67be50417f59c2c2f167def9a775 --dtype bfloat16 --prompts 2 --max-seq-len 64 --dim-batch 8 --purpose pipeline_check --output artifacts/lens/qwen2.5-0.5b-pipeline-check/lens.pt
uv run --project ../Jacobian/jacobian-lens python scripts/jlens_bridge.py apply --model Qwen/Qwen2.5-0.5B-Instruct --revision 7ae557604adf67be50417f59c2c2f167def9a775 --dtype bfloat16 --lens artifacts/lens/qwen2.5-0.5b-pipeline-check/lens.pt --inputs artifacts/lens/smoke-final-0p5b/lens_inputs.jsonl --output artifacts/lens/smoke-final-0p5b/readout-pipeline-check.jsonl
```

## Free Colab GPU

`notebooks/colab_gpu_checks.ipynb` runs the same steps on a free Colab T4 with
`--device cuda --dtype float32` (no native bfloat16 on the T4). Create the upload with
`git bundle create artifacts/colab/irsa.bundle HEAD feat/research-foundation`, upload it
in the notebook, and unpack the downloaded `colab-artifacts.zip` into `artifacts/`.

## Named positions

- `current_identity`: last token of the identity after "Current executor: ".
- `affected_identity`: last token of the identity after "belonging to ".
- `decision`: last prompt token (the newline opening the assistant turn), whose
  next-token distribution is scored for options A and B.

Qwen tokenizes identities such as "K7" as " K" + "7"; the last token is used. The full
eight-position semantic map in the implementation plan (M5) is not yet implemented.

## Caveats

- No pre-fitted lens exists for Qwen2.5 in the walkthrough's lens repository
  (`neuronpedia/jacobian-lens`, revision `qwen-n1000`), which lists Qwen3.5-4B and
  Qwen3.6-27B. Lenses for this project's models must be fitted locally.
- Fitting cost: one forward pass plus ceil(d_model / dim_batch) backward passes per
  prompt (112 at d_model 896 and dim_batch 8). The paper uses 1,000 sequences of 128
  tokens; the README describes about 100 as usable.
- The corpus is streamed WikiText-103 without a pinned dataset revision; the bridge
  records a SHA-256 of the exact prompt texts used.
- Lenses are fitted on raw web text and applied to chat-formatted prompts. Whether the
  average Jacobian transfers to this distribution is untested here.
- Lenses with `purpose: pipeline_check` (for example the 2-prompt, 64-token bfloat16
  fit) only test the plumbing and must not support any finding.
- Lens readouts are descriptive. Causal claims require the interventions in M6.

float16 (CUDA only) is supported for GPUs without native bfloat16, such as the T4. The
bridge refuses to save a lens with non-finite Jacobian entries and refuses non-finite
readout logits. Fit metadata records `fit_seconds_per_prompt`. The Qwen2.5-3B
feasibility check is `notebooks/colab_lens_3b_check.ipynb`.
