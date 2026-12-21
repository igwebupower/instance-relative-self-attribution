"""Pinned Transformers adapter for deterministic conditional option scoring."""

from __future__ import annotations

import hashlib
import math
import time
from collections.abc import Sequence
from typing import Any

from irsa.statistics import OptionScores

SUPPORTED_DTYPES = ("float32", "bfloat16", "float16")
SUPPORTED_DEVICES = ("cpu", "cuda")


def check_revision(model_id: str, revision: str) -> None:
    if not model_id or len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Model ID and full 40-character lowercase revision are required")


def render_chat(tokenizer: Any, prompt: str, system_prompt: str, answer_prefix: str = "") -> str:
    """Render one user turn and open the assistant turn.

    The system message is always passed explicitly. Some chat templates otherwise insert
    a default system message that asserts a model identity, which would confound
    instance-relative identity manipulations. An empty string yields an empty system turn.
    """
    if not isinstance(system_prompt, str):
        raise ValueError("An explicit system prompt string is required (it may be empty)")
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt},
    ]
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    if prompt not in text:
        raise ValueError("Chat template altered the visible prompt text")
    return text + answer_prefix


def option_continuations(
    tokenizer: Any, text: str, options: Sequence[str]
) -> tuple[list[int], list[list[int]]]:
    """Tokenize the rendered text and each option continuation, rejecting merges.

    Special tokens come from the chat template, so no further special tokens are added.
    """
    if len(options) < 2 or len(set(options)) != len(options):
        raise ValueError("At least two distinct option strings are required")
    prefix = tokenizer(text, add_special_tokens=False)["input_ids"]
    continuations = []
    for option in options:
        combined = tokenizer(text + option, add_special_tokens=False)["input_ids"]
        if combined[: len(prefix)] != prefix:
            raise ValueError("Prompt/option token boundary is ambiguous for this tokenizer")
        if len(combined) <= len(prefix):
            raise ValueError("Option produced no continuation tokens")
        continuations.append(combined[len(prefix) :])
    if len({tuple(tokens) for tokens in continuations}) != len(continuations):
        raise ValueError("Options tokenize identically")
    return prefix, continuations


def load_tokenizer(model_id: str, revision: str) -> Any:
    check_revision(model_id, revision)
    try:
        from transformers import AutoTokenizer
    except ImportError as error:
        raise RuntimeError(
            "Install the optional model dependencies (uv sync --extra model)"
        ) from error
    return AutoTokenizer.from_pretrained(model_id, revision=revision)


def tokenizer_metadata(tokenizer: Any) -> dict[str, Any]:
    template = tokenizer.chat_template or ""
    return {
        "tokenizer_class": type(tokenizer).__name__,
        "chat_template_sha256": hashlib.sha256(template.encode()).hexdigest(),
        "vocabulary_size": len(tokenizer),
    }


class TransformersAdapter:
    """Score each option as a continuation of the chat-rendered prompt.

    Loading is explicit and may use substantial RAM (about two bytes per parameter in
    bfloat16 or float16, four in float32). float16 is for GPUs without native bfloat16
    (such as the T4) and is CUDA-only; non-finite scores raise instead of being stored.
    Evaluation mode, no generation and no sampling. When all options are single tokens,
    one forward pass scores them all; otherwise each option is scored with its own pass.
    Log-softmax is computed in float32.
    """

    def __init__(
        self,
        model_id: str,
        revision: str,
        *,
        system_prompt: str,
        answer_prefix: str = "",
        device: str = "cpu",
        dtype: str = "bfloat16",
    ) -> None:
        check_revision(model_id, revision)
        if device not in SUPPORTED_DEVICES:
            raise ValueError(f"Supported devices are {', '.join(SUPPORTED_DEVICES)}")
        if dtype not in SUPPORTED_DTYPES:
            raise ValueError(f"Supported dtypes are {', '.join(SUPPORTED_DTYPES)}")
        if dtype == "float16" and device != "cuda":
            raise ValueError("float16 is supported only with --device cuda")
        if not isinstance(system_prompt, str):
            raise ValueError("An explicit system prompt string is required (it may be empty)")
        try:
            import torch
            from transformers import AutoModelForCausalLM
        except ImportError as error:
            raise RuntimeError(
                "Install the optional model dependencies (uv sync --extra model)"
            ) from error

        if device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but no CUDA device is available")
        if device == "cuda" and dtype == "bfloat16" and not torch.cuda.is_bf16_supported():
            raise RuntimeError("This GPU lacks native bfloat16; use --dtype float32")
        self._torch = torch
        self.device = device
        self.model_id = model_id
        self.revision = revision
        self.dtype = dtype
        self.system_prompt = system_prompt
        self.answer_prefix = answer_prefix
        torch.manual_seed(0)
        started = time.perf_counter()
        self.tokenizer = load_tokenizer(model_id, revision)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            revision=revision,
            torch_dtype=getattr(torch, dtype),
            low_cpu_mem_usage=True,
        )
        self.model.to(device)
        self.model.eval()
        if device == "cuda":
            torch.cuda.synchronize()
        self.load_seconds = time.perf_counter() - started

    def reset_peak_memory(self) -> None:
        if self.device == "cuda":
            self._torch.cuda.reset_peak_memory_stats()

    def resource_usage(self) -> dict[str, Any]:
        """Measurements kept outside metadata so they never enter the run fingerprint."""
        cuda = self.device == "cuda"
        return {
            "load_seconds": self.load_seconds,
            "peak_cuda_allocated_bytes": (
                int(self._torch.cuda.max_memory_allocated()) if cuda else None
            ),
            "peak_cuda_reserved_bytes": (
                int(self._torch.cuda.max_memory_reserved()) if cuda else None
            ),
        }

    def metadata(self) -> dict[str, Any]:
        return {
            "source": "model",
            "adapter": "transformers_chat_conditional_score_v2",
            "model_id": self.model_id,
            "model_revision": self.revision,
            "tokenizer_id": self.model_id,
            "tokenizer_revision": self.revision,
            **tokenizer_metadata(self.tokenizer),
            "system_prompt": self.system_prompt,
            "answer_prefix": self.answer_prefix,
            "device": self.device,
            "device_name": (
                self._torch.cuda.get_device_name(0) if self.device == "cuda" else "cpu"
            ),
            "cuda_version": self._torch.version.cuda if self.device == "cuda" else None,
            "dtype": self.dtype,
            "torch_version": self._torch.__version__,
            "scoring": "chat_rendered_full_conditional_log_probability",
        }

    def score_options(self, prompt: str, options: list[str]) -> OptionScores:
        if len(options) != 2:
            raise ValueError("Decisions require exactly two options")
        return OptionScores(*self.score_choices(prompt, options))

    def score_choices(self, prompt: str, options: list[str]) -> list[float]:
        """Full conditional log probability of each option string (two or more)."""
        text = render_chat(self.tokenizer, prompt, self.system_prompt, self.answer_prefix)
        prefix, continuations = option_continuations(self.tokenizer, text, options)
        torch = self._torch
        with torch.inference_mode():
            if all(len(tokens) == 1 for tokens in continuations):
                input_ids = torch.tensor([prefix], dtype=torch.long, device=self.device)
                logits = self.model(input_ids=input_ids, use_cache=False).logits[0, -1]
                log_probabilities = torch.log_softmax(logits.float(), dim=-1)
                scores = [float(log_probabilities[tokens[0]].item()) for tokens in continuations]
            else:
                scores = []
                for tokens in continuations:
                    input_ids = torch.tensor(
                        [prefix + tokens], dtype=torch.long, device=self.device
                    )
                    logits = self.model(input_ids=input_ids, use_cache=False).logits[0]
                    log_probabilities = torch.log_softmax(logits.float(), dim=-1)
                    positions = torch.arange(
                        len(prefix), len(prefix) + len(tokens), device=self.device
                    )
                    targets = input_ids[0, len(prefix) :]
                    scores.append(float(log_probabilities[positions - 1, targets].sum().item()))
        if not all(math.isfinite(score) for score in scores):
            raise ValueError("Non-finite option scores (possible reduced-precision overflow)")
        return scores


def tokenizer_report(
    rows: list[dict[str, Any]],
    tokenizer: Any,
    *,
    system_prompt: str,
    answer_prefix: str = "",
) -> dict[str, Any]:
    """Validate every visible prompt's boundaries and summarise token counts by condition.

    Uses only model-visible fields plus condition labels for grouping. No weights needed.
    """
    from collections import defaultdict

    lengths: dict[str, list[int]] = defaultdict(list)
    by_cell: dict[tuple[str, str, str], dict[str, int]] = defaultdict(dict)
    option_tokens: set[tuple[tuple[int, ...], ...]] = set()
    for row in rows:
        text = render_chat(tokenizer, row["visible"]["prompt"], system_prompt, answer_prefix)
        prefix, continuations = option_continuations(tokenizer, text, row["visible"]["options"])
        option_tokens.add(tuple(tuple(tokens) for tokens in continuations))
        truth = row["truth"]
        lengths[f"{truth['outcome']}/{truth['attribution']}"].append(len(prefix))
        by_cell[(row["base_id"], truth["current"], truth["outcome"])][truth["attribution"]] = len(
            prefix
        )
    if len(option_tokens) != 1:
        raise ValueError("Option tokenization differs across prompts")
    self_other = [
        abs(cell["self"] - cell["other"])
        for cell in by_cell.values()
        if set(cell) == {"self", "other"}
    ]
    return {
        "trials": len(rows),
        "boundary_violations": 0,
        "option_token_ids": [list(tokens) for tokens in next(iter(option_tokens))],
        "single_token_options": all(len(t) == 1 for t in next(iter(option_tokens))),
        "prompt_tokens_by_outcome_attribution": {
            key: {"mean": sum(values) / len(values), "min": min(values), "max": max(values)}
            for key, values in sorted(lengths.items())
        },
        "paired_self_other_cells": len(self_other),
        "max_self_other_token_difference": max(self_other, default=None),
        "mean_self_other_token_difference": sum(self_other) / len(self_other)
        if self_other
        else None,
        **tokenizer_metadata(tokenizer),
        "system_prompt": system_prompt,
        "answer_prefix": answer_prefix,
    }


def comprehension_tokenizer_report(
    items: Sequence[dict[str, Any]],
    tokenizer: Any,
    *,
    system_prompt: str,
    answer_prefix: str = "",
) -> dict[str, Any]:
    """Validate comprehension prompt/letter boundaries; letters must be single tokens."""
    from collections import defaultdict

    lengths: dict[str, list[int]] = defaultdict(list)
    letter_tokens: dict[str, set[tuple[int, ...]]] = defaultdict(set)
    for item in items:
        text = render_chat(tokenizer, item["visible"]["prompt"], system_prompt, answer_prefix)
        prefix, continuations = option_continuations(tokenizer, text, item["visible"]["options"])
        lengths[item["category"]].append(len(prefix))
        for letter, tokens in zip(item["visible"]["options"], continuations, strict=True):
            letter_tokens[letter].add(tuple(tokens))
    if any(len(ids) != 1 for ids in letter_tokens.values()):
        raise ValueError("A letter tokenizes differently across prompts")
    return {
        "items": len(items),
        "boundary_violations": 0,
        "letter_token_ids": {k: list(next(iter(v))) for k, v in sorted(letter_tokens.items())},
        "single_token_letters": all(len(next(iter(v))) == 1 for v in letter_tokens.values()),
        "prompt_tokens_by_category": {
            key: {"items": len(v), "mean": sum(v) / len(v), "min": min(v), "max": max(v)}
            for key, v in sorted(lengths.items())
        },
        **tokenizer_metadata(tokenizer),
        "system_prompt": system_prompt,
        "answer_prefix": answer_prefix,
    }
