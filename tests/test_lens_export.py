"""Lens export: exact token alignment, named positions and no ground-truth leakage."""

import pytest

from irsa.dataset import generate
from irsa.lens_export import export_lens_inputs, lens_record


class OffsetTokenizer:
    """Whitespace-and-punctuation tokenizer with offsets and a ChatML-like template."""

    chat_template = "fake-template"

    def __len__(self):
        return 100_000

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        body = "".join(f"<|{m['role']}|>{m['content']}<|end|>" for m in messages)
        return body + "<|assistant|>"

    def _pieces(self, text):
        pieces, start = [], 0
        for index, char in enumerate(text):
            if char in " .:\n|<>":
                if start < index:
                    pieces.append((start, index))
                pieces.append((index, index + 1))
                start = index + 1
        if start < len(text):
            pieces.append((start, len(text)))
        return pieces

    def __call__(self, text, add_special_tokens, return_offsets_mapping=False):
        assert add_special_tokens is False
        offsets = self._pieces(text)
        ids = [hash(text[a:b]) % 99_991 for a, b in offsets]
        result = {"input_ids": ids}
        if return_offsets_mapping:
            result["offset_mapping"] = offsets
        return result


@pytest.fixture(scope="module")
def rows():
    return generate(24, seed=42)


def test_positions_point_at_identity_tokens_and_decision(rows):
    tokenizer = OffsetTokenizer()
    for row in rows:
        record = lens_record(row, tokenizer, system_prompt="")
        offsets = tokenizer(record["text"], add_special_tokens=False, return_offsets_mapping=True)[
            "offset_mapping"
        ]
        text = record["text"]
        current = offsets[record["positions"]["current_identity"]]
        affected = offsets[record["positions"]["affected_identity"]]
        assert text[current[0] : current[1]] == row["truth"]["current"]
        assert text[affected[0] : affected[1]] == row["truth"]["affected"]
        assert text[: current[0]].endswith("Current executor: ")
        assert text[: affected[0]].endswith("belonging to ")
        assert record["positions"]["decision"] == len(record["input_ids"]) - 1


def test_export_contains_no_condition_labels_or_truth(rows):
    records, manifest = export_lens_inputs(
        rows, OffsetTokenizer(), split="development", design="matched_final", system_prompt=""
    )
    assert manifest["records"] == len(records) == 24
    assert [r["trial_id"] for r in records] == sorted(r["trial_id"] for r in records)
    for record in records:
        assert set(record) == {
            "export_version",
            "trial_id",
            "text",
            "input_ids",
            "positions",
            "option_token_ids",
        }
        for forbidden in ("attribution", "outcome", "condition", "truth", "base_id"):
            assert forbidden not in record


def test_export_rejects_missing_partition_and_ambiguous_anchor(rows):
    with pytest.raises(ValueError, match="No trials"):
        export_lens_inputs(
            rows, OffsetTokenizer(), split="confirmation", design="matched_final", system_prompt=""
        )
    corrupt = dict(rows[0])
    corrupt["visible"] = dict(rows[0]["visible"])
    corrupt["visible"]["prompt"] += "\nCurrent executor: " + rows[0]["truth"]["current"]
    with pytest.raises(ValueError, match="exactly once"):
        lens_record(corrupt, OffsetTokenizer(), system_prompt="")
