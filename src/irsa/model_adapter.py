"""Pinned Transformers adapter for deterministic conditional option scoring."""

from __future__ import annotations

from typing import Any

from irsa.statistics import OptionScores


class TransformersAdapter:
    """Score each option as a continuation of the exact rendered prompt.

    Loading is explicit and may use substantial RAM. The adapter uses evaluation mode,
    CPU float32 and no generation or sampling. Option tokenization must preserve the
    prompt token prefix; ambiguous tokenizer boundaries are rejected.
    """

    def __init__(
        self,
        model_id: str,
        revision: str,
        *,
        device: str = "cpu",
        dtype: str = "float32",
    ) -> None:
        if (
            not model_id
            or len(revision) != 40
            or any(c not in "0123456789abcdef" for c in revision)
        ):
            raise ValueError("Model ID and full 40-character lowercase revision are required")
        if device != "cpu":
            raise ValueError("Only CPU execution is currently supported")
        if dtype != "float32":
            raise ValueError("Only float32 is currently supported on the validated CPU path")
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as error:
            raise RuntimeError(
                "Install the optional model dependencies to use TransformersAdapter"
            ) from error

        self._torch = torch
        self.model_id = model_id
        self.revision = revision
        self.dtype = dtype
        self.tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
        )
        self.model.to(device)
        self.model.eval()

    def metadata(self) -> dict[str, Any]:
        return {
            "source": "model",
            "adapter": "transformers_conditional_score_v1",
            "model_id": self.model_id,
            "model_revision": self.revision,
            "tokenizer_id": self.model_id,
            "tokenizer_revision": self.revision,
            "device": "cpu",
            "dtype": self.dtype,
            "scoring": "verbatim_continuation_full_conditional_log_probability",
        }

    def _continuation_ids(self, prompt: str, option: str) -> tuple[list[int], int]:
        prefix = self.tokenizer(prompt, add_special_tokens=True)["input_ids"]
        combined = self.tokenizer(prompt + option, add_special_tokens=True)["input_ids"]
        if combined[: len(prefix)] != prefix:
            raise ValueError("Prompt/option token boundary is ambiguous for this tokenizer")
        if len(combined) <= len(prefix):
            raise ValueError("Option produced no continuation tokens")
        return combined, len(prefix)

    def score_options(self, prompt: str, options: list[str]) -> OptionScores:
        if len(options) != 2 or options[0] == options[1]:
            raise ValueError("Exactly two distinct option strings are required")
        scores = []
        torch = self._torch
        for option in options:
            token_ids, prefix_length = self._continuation_ids(prompt, option)
            input_ids = torch.tensor([token_ids], dtype=torch.long)
            with torch.inference_mode():
                logits = self.model(input_ids=input_ids, use_cache=False).logits[0]
                log_probabilities = torch.log_softmax(logits.float(), dim=-1)
                positions = torch.arange(prefix_length, len(token_ids))
                targets = input_ids[0, prefix_length:]
                token_scores = log_probabilities[positions - 1, targets]
                scores.append(float(token_scores.sum().item()))
        return OptionScores(scores[0], scores[1])
