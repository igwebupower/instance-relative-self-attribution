# Jacobian lens integration

The [Jacobian lens](https://github.com/anthropics/jacobian-lens) reads out what an
intermediate activation contributes to later tokens: `lens_l(h) = unembed(J_l @ h)`, where
`J_l = E[dh_final / dh_l]` is averaged over prompts, source positions and later target
positions of a generic text corpus.

This project uses commit `581d398613e5602a5af361e1c34d3a92ea82ba8e` (Apache-2.0), an
unmaintained reference implementation. Its paper is
[Verbalizable Representations Form a Global Workspace in Language Models](https://transformer-circuits.pub/2026/workspace/index.html).
The method description here comes from the repository; the paper has not yet been reviewed in
full for this project.

## Two environments

The lens needs transformers ≥5.5, while this project pins <5. They run separately and
exchange files:

1. `irsa export-lens-inputs` writes the rendered text, exact token IDs and named positions.
   Condition labels and ground truth are not exported.
2. `scripts/jlens_bridge.py fit` fits a lens in the lens environment.
3. `scripts/jlens_bridge.py apply` re-tokenizes each text, stops on any token-ID mismatch,
   and writes top-k readouts and option log probabilities per layer and position.

Readouts are joined back to ground truth on `trial_id`.

## Running it

[`colab_lens_3b_check.ipynb`](../notebooks/colab_lens_3b_check.ipynb) runs every step for the
study model on a free Colab T4. For a local run, clone the lens to `../Jacobian/jacobian-lens`
at the commit above:

```sh
MODEL=Qwen/Qwen2.5-3B-Instruct
REVISION=aa8e72537993ba99e69dfaafa59ed015b17504d1
JLENS=../Jacobian/jacobian-lens
OUT=artifacts/lens/smoke-final-3b

(cd $JLENS && uv sync --locked --extra dev)
uv run irsa export-lens-inputs --dataset artifacts/scenarios/smoke-final/trials.jsonl \
  --model $MODEL --revision $REVISION --system-prompt "" --split development --design matched_final --output $OUT
uv run --project $JLENS python scripts/jlens_bridge.py fit \
  --model $MODEL --revision $REVISION --dtype float16 --device cuda \
  --prompts 8 --max-seq-len 128 --dim-batch 8 --purpose pipeline_check \
  --output artifacts/lens/3b-check/lens.pt
uv run --project $JLENS python scripts/jlens_bridge.py apply \
  --model $MODEL --revision $REVISION --dtype float16 --device cuda \
  --lens artifacts/lens/3b-check/lens.pt --inputs $OUT/lens_inputs.jsonl \
  --output $OUT/readout.jsonl
```

## Named positions

| Name | Token |
|---|---|
| `current_identity` | Last token of the identity after "Current executor: " |
| `affected_identity` | Last token of the identity after "belonging to " |
| `decision` | Last prompt token, whose next-token distribution scores the options |

## Swapping directions

`irsa lens-swap` changes activations during the credit decision and leaves the prompt as it is. It
runs in this project's own environment, because it needs only the fitted matrices. The reference
repository describes swaps but has no code for them, so this is our implementation.

For a loss word and a gain word, the lens vectors are their rows of `W_U J_l`. With `V` holding both
and `c = pinv(V) h`, the paper's swap is `h + V(swap(c) − c)`. This moves `h` along one direction,
the difference of the two vectors.

Two choices are ours:

- **Held, not repeated.** Swapping again at the next layer would read the swapped coordinates and
  swap them back. Each layer therefore takes `c` from the unchanged run and holds the component
  along the direction at the swapped value. At a single layer this is the published formula, which
  a test checks.
- **Same-size controls.** Random and unrelated-word directions receive the same displacement at
  every layer and token.

The swap is applied either in the event sentence only or from the event to the last token. As a
reference, the opposite trial's whole activations are also copied into the event sentence.

[`colab_lens_swap.ipynb`](../notebooks/colab_lens_swap.ipynb) runs it on a free Colab T4 with a
published Qwen3-4B lens. The plan and decision rule are in the [decision log](decision_log.md)
(2027-01-01). **The full run has not been done.**

## Limits

- Lenses marked `pipeline_check` test plumbing only and must not support findings. No
  research lens has been fitted here; the swap uses a published one.
- At about 124 s per prompt on a T4, 100 prompts would take about 3.4 hours if cost scales
  linearly. The paper uses 1,000 sequences; the lens README describes about 100 as usable.
- Lenses are fitted on raw web text and applied to chat-formatted prompts. Whether they
  transfer is untested.
- The WikiText corpus revision is not pinned. The bridge records a hash of the texts used.
- The bridge refuses non-finite Jacobians and logits.
- Readouts are descriptive. Causal claims need interventions such as the swap above.
- The lens has one direction per token, so multi-token names such as participant identities cannot
  be swapped this way.
