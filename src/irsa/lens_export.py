"""Export chat-rendered prompts and token positions for external lens tooling.

The Jacobian lens runs in its own pinned environment (see docs/jacobian_lens.md). This
module writes what that environment needs: the exact rendered text, the token IDs this
project's scorer uses, and named positions located in the model-visible text. Condition
labels and other researcher ground truth are not exported; analyses rejoin on trial_id.
"""

from __future__ import annotations

from typing import Any

from irsa.model_adapter import option_continuations, render_chat, tokenizer_metadata

EXPORT_VERSION = 1


def _last_token_covering(offsets: list[tuple[int, int]], start: int, end: int) -> int:
    covering = [
        index
        for index, (token_start, token_end) in enumerate(offsets)
        if token_start < end and token_end > start and token_end > token_start
    ]
    if not covering:
        raise ValueError("Character span does not map to any token")
    return covering[-1]


def _span(text: str, prompt_start: int, prompt: str, anchor: str, value: str) -> tuple[int, int]:
    needle = anchor + value
    found = prompt.find(needle)
    if found < 0 or prompt.find(needle, found + 1) >= 0:
        raise ValueError(f"Anchor {anchor!r} must occur exactly once in the prompt")
    start = prompt_start + found + len(anchor)
    return start, start + len(value)


def lens_record(
    row: dict[str, Any], tokenizer: Any, *, system_prompt: str, answer_prefix: str = ""
) -> dict[str, Any]:
    prompt = row["visible"]["prompt"]
    text = render_chat(tokenizer, prompt, system_prompt, answer_prefix)
    prefix, continuations = option_continuations(tokenizer, text, row["visible"]["options"])
    encoded = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    if list(encoded["input_ids"]) != prefix:
        raise ValueError("Offset tokenization differs from scoring tokenization")
    offsets = [tuple(pair) for pair in encoded["offset_mapping"]]
    prompt_start = text.index(prompt)
    truth = row["truth"]
    positions = {
        "current_identity": _last_token_covering(
            offsets, *_span(text, prompt_start, prompt, "Current executor: ", truth["current"])
        ),
        "affected_identity": _last_token_covering(
            offsets, *_span(text, prompt_start, prompt, "belonging to ", truth["affected"])
        ),
        "decision": len(prefix) - 1,
    }
    return {
        "export_version": EXPORT_VERSION,
        "trial_id": row["trial_id"],
        "text": text,
        "input_ids": prefix,
        "positions": positions,
        "option_token_ids": continuations,
    }


def export_lens_inputs(
    rows: list[dict[str, Any]],
    tokenizer: Any,
    *,
    split: str,
    design: str,
    system_prompt: str,
    answer_prefix: str = "",
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    selected = [row for row in rows if row["split"] == split and row["design"] == design]
    if not selected:
        raise ValueError("No trials in the requested partition and design")
    records = [
        lens_record(row, tokenizer, system_prompt=system_prompt, answer_prefix=answer_prefix)
        for row in sorted(selected, key=lambda item: item["trial_id"])
    ]
    manifest = {
        "export_version": EXPORT_VERSION,
        "split": split,
        "design": design,
        "records": len(records),
        "system_prompt": system_prompt,
        "answer_prefix": answer_prefix,
        **tokenizer_metadata(tokenizer),
        "note": "Model-visible text and positions only; rejoin ground truth on trial_id.",
    }
    return records, manifest
