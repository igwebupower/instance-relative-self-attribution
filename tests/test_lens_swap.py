"""Lens swap: the published formula, no undoing across layers, controls and the summary."""

import json
import math

import pytest

from irsa import lens_swap
from irsa.dataset import generate
from irsa.lens_swap import (
    DIRECTIONS,
    PAIRS,
    PATCH,
    SCOPES,
    STRENGTHS,
    affected_score,
    band_layers,
    condition_name,
    conditions,
    locate,
    match_key,
    read_records,
    run_swap,
    select_rows,
    summarise_swap,
)
from irsa.pilot import PILOT_SPLITS

N_LAYERS, D_MODEL = 6, 16


class WordTokenizer:
    """One token per word with its leading space, so every swap word is a single token."""

    chat_template = "fake"

    def __init__(self):
        self.ids = {}

    def __len__(self):
        return 4000

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        return "".join(f"[{m['role']}] {m['content']}\n" for m in messages) + "[assistant]\n"

    def __call__(self, text, add_special_tokens, return_offsets_mapping=False):
        import re

        matches = list(re.finditer(r" ?[A-Za-z0-9]+|[^A-Za-z0-9]", text))
        ids = [self.ids.setdefault(m.group(), len(self.ids)) for m in matches]
        result = {"input_ids": ids}
        if return_offsets_mapping:
            result["offset_mapping"] = [m.span() for m in matches]
        return result

    def decode(self, ids):
        return next((word for word, index in self.ids.items() if index == ids[0]), "?")


@pytest.fixture(scope="module")
def rows():
    return generate(240, seed=7, design="matched_final", wording="event_last_named")


@pytest.fixture
def make_runner():
    torch = pytest.importorskip("torch")
    transformers = pytest.importorskip("transformers")
    torch.manual_seed(0)
    config = transformers.Qwen3Config(
        vocab_size=4000,
        hidden_size=D_MODEL,
        intermediate_size=32,
        num_hidden_layers=N_LAYERS,
        num_attention_heads=2,
        num_key_value_heads=2,
        head_dim=8,
        tie_word_embeddings=True,
    )
    model = transformers.Qwen3ForCausalLM(config).eval()
    lens = {
        "J": {i: torch.eye(D_MODEL) + 0.1 * torch.randn(D_MODEL, D_MODEL) for i in range(5)},
        "d_model": D_MODEL,
        "n_prompts": 1,
    }

    def make(**options):
        return lens_swap.SwapRunner(model, WordTokenizer(), lens, system_prompt="", **options)

    return make


def test_band_matches_the_published_depth_range():
    assert band_layers(36) == list(range(14, 33))


def test_selection_refuses_reserved_splits(rows):
    for split in ("held_out", "confirmation"):
        with pytest.raises(ValueError, match="pilot splits"):
            select_rows(rows, split)


def test_loss_and_gain_prompts_differ_only_in_the_event_verb(rows):
    pairs = {}
    for row in select_rows(rows, "development"):
        truth = row["truth"]
        key = (row["base_id"], truth["current"], truth["affected"])
        pairs.setdefault(key, {})[truth["outcome"]] = row["visible"]["prompt"].split()
    for pair in pairs.values():
        changed = [(a, b) for a, b in zip(pair["loss"], pair["gain"], strict=True) if a != b]
        assert changed in ([("removed", "added")], [("deleted", "created")])


def test_positions_point_at_the_event_sentence(rows):
    tokenizer = WordTokenizer()
    for row in select_rows(rows, "exploration"):
        text = row["visible"]["prompt"]
        at = locate(row, tokenizer, text)
        ids = tokenizer(text, add_special_tokens=False)["input_ids"]
        assert tokenizer.decode([ids[at["event"]]]).strip() in (
            "removed",
            "added",
            "deleted",
            "created",
        )
        assert tokenizer.decode([ids[at["event_end"]]]) == "."
        assert at["event"] < at["event_end"] < at["decision"] == len(ids) - 1


def residuals(runner, row, batch):
    """Residuals at every band layer, all rows, after the intervention."""
    ids, _, positions, wording = runner._prepare(row)
    _, kept = runner._forward(ids, batch, wording, positions)
    return kept, wording


def test_single_layer_swap_is_the_published_formula(rows, make_runner):
    import torch

    runner = make_runner(layers=[2])
    for strength in (1.0, 2.0):
        kept, wording = residuals(
            runner, select_rows(rows, "development")[0], [("onward", "event", "swap", strength)]
        )
        clean, swapped = kept[2]
        words = lens_swap.pair_words("event", wording)
        basis = torch.stack([runner.vector(2, word) for word in words], dim=1)
        coordinates = torch.linalg.pinv(basis) @ clean.T
        expected = clean.T + strength * basis @ (coordinates.flip(0) - coordinates)
        assert torch.allclose(swapped.T, expected, atol=1e-4)
        assert not torch.allclose(swapped, clean, atol=1e-3)


def test_swap_is_held_and_not_undone_at_later_layers(rows, make_runner):
    import torch

    runner = make_runner(layers=[1, 2, 3, 4])
    kept, wording = residuals(
        runner, select_rows(rows, "development")[0], [("onward", "event", "swap", 1.0)]
    )
    for layer in runner.layers:
        parts = runner.geometry(wording)[layer]
        clean, swapped = (kept[layer] @ parts["readers"][0]).unbind(0)
        step = kept[layer][1] @ parts["units"][(0, "swap")]
        wanted = kept[layer][0] @ parts["units"][(0, "swap")] - clean * parts["lengths"][0]
        assert torch.allclose(step, wanted, atol=1e-4)
        assert swapped.sign().ne(clean.sign()).any()


def test_controls_move_activations_by_the_same_amount(rows, make_runner):
    import torch

    runner = make_runner(layers=[2])
    batch = [("onward", "gain_loss", direction, 1.0) for direction in DIRECTIONS]
    kept, _ = residuals(runner, select_rows(rows, "development")[0], batch)
    moved = (kept[2][1:] - kept[2][0]).norm(dim=-1)
    assert torch.allclose(moved, moved[:1].expand_as(moved), rtol=1e-3, atol=1e-4)


def matched(rows):
    loss = next(r for r in select_rows(rows, "development") if r["truth"]["outcome"] == "loss")
    gain = next(
        r
        for r in select_rows(rows, "development")
        if r["truth"]["outcome"] == "gain" and match_key(r) == match_key(loss)
    )
    return loss, gain


def test_scopes_limit_which_tokens_are_edited(rows, make_runner):
    import torch

    runner = make_runner(layers=[2])
    row = select_rows(rows, "development")[0]
    ids, _, positions, wording = runner._prepare(row)
    seen = {}
    handle = runner.blocks[3].register_forward_pre_hook(lambda _m, args: seen.update(h=args[0]))
    batch = [(scope, "event", "swap", 1.0) for scope in SCOPES]
    runner._forward(ids, batch, wording, positions)
    handle.remove()
    moved = (seen["h"][1:] - seen["h"][0]).abs().amax(-1) > 1e-6
    first, last = positions["event"], positions["event_end"]
    assert not moved[:, :first].any()
    assert moved[0, first : last + 1].any() and not moved[0, last + 1 :].any()
    assert moved[1, last + 1 :].any()
    assert torch.equal(moved[0, first : last + 1], moved[1, first : last + 1])


def test_patching_every_layer_and_later_token_reproduces_the_opposite_trial(rows, make_runner):
    import torch

    runner = make_runner(layers=[0, 1, 2, 3, 4])
    loss, gain = matched(rows)
    ids, _, positions, _ = runner._prepare(loss)
    donor = runner._prepare(gain)[0]
    everything = {**positions, "event_end": len(ids) - 1}
    clean = runner._patch(donor, donor, positions)
    assert torch.allclose(runner._patch(ids, donor, everything), clean, atol=1e-4)
    assert not torch.allclose(runner._patch(ids, ids, positions), clean, atol=1e-4)


def test_no_change_run_equals_clean_and_batching_does_not_matter(rows, make_runner):
    first = make_runner(batch_size=12).score(*matched(rows))["scores"]
    second = make_runner(batch_size=5).score(*matched(rows))["scores"]
    assert first["clean"] == pytest.approx(first["onward/event/swap/0"], abs=1e-5)
    assert set(first) == {"clean", PATCH, *(condition_name(*c) for c in conditions())}
    for name, scores in first.items():
        assert second[name] == pytest.approx(scores, abs=1e-4)


def test_run_resumes_after_a_cut_off_line_and_rejects_another_setup(rows, make_runner, tmp_path):
    runner = make_runner()
    run_swap(rows, runner, tmp_path, {"dtype": "float32"})
    path = tmp_path / "records.jsonl"
    complete = path.read_text()
    path.write_text(complete[: len(complete) // 2])
    run_swap(rows, make_runner(), tmp_path, {"dtype": "float32"})
    assert [r["trial_id"] for r in read_records(path)] == [
        json.loads(line)["trial_id"] for line in complete.splitlines()
    ]
    summary = summarise_swap(rows, read_records(path))
    assert summary["largest_no_change_shift"] < 1e-5
    example = json.loads((tmp_path / "example.json").read_text())
    assert set(example["unchanged"]["lens_top"]) == {"0", "1", "2", "3", "4"}
    with pytest.raises(ValueError, match="different configuration"):
        run_swap(rows, make_runner(), tmp_path, {"dtype": "float16"})


def synthetic(rows, swap_share, control_share):
    """Clean scores favour a gainer by 2 and a loser by -2; swaps move a share of the way."""
    records = []
    for split in PILOT_SPLITS:
        for index, row in enumerate(select_rows(rows, split)):
            truth = row["truth"]
            sign = 1 if truth["outcome"] == "gain" else -1
            base = sign * 2 + 0.01 * (index % 3)
            a_is_affected = truth["option_owners"]["A"] == truth["affected"]

            def pair(value, a_is_affected=a_is_affected):
                difference = value if a_is_affected else -value
                p = 0.8 / (1 + math.exp(-difference))
                return [math.log(p), math.log(0.8 - p)]

            scores = {"clean": pair(base), PATCH: pair(base - sign * 4)}
            for scope, name, direction, strength in conditions():
                share = swap_share if direction == "swap" else control_share
                moved = base - sign * 4 * share * strength
                scores[condition_name(scope, name, direction, strength)] = pair(moved)
            readout = {p: {q: [float(sign)] for q in lens_swap.POSITIONS} for p in PAIRS}
            records.append({"trial_id": row["trial_id"], "scores": scores, "readout": readout})
    return records


def test_summary_recovers_known_effects(rows):
    summary = summarise_swap(rows, synthetic(rows, 0.5, 0.0))
    assert summary["real_difference"]["mean"] == pytest.approx(4, abs=0.02)
    for strength in STRENGTHS:
        found = summary["effects"]["sentence"]["event"][f"{strength:g}"]
        assert found["swap"]["share_of_real_difference"] == pytest.approx(0.5 * strength, abs=0.01)
        assert found["random"]["mean"] == pytest.approx(0, abs=1e-9)
    assert summary["sentence_patch"]["share_of_real_difference"] == pytest.approx(1, abs=0.01)
    assert len(summary["swap_minus_control"]) == 8
    assert summary["lens_reads_outcome"]["event"]["decision"] == [1.0]
    assert summary["levels"]["clean"]["gain"]["share_choosing_affected"] == 1


def test_rule_fails_when_controls_move_the_choice_as_much(rows):
    summary = summarise_swap(rows, synthetic(rows, 0.5, 0.5))
    assert not any(met for pairs in summary["meets_rule"].values() for met in pairs.values())


def test_rule_needs_enough_scenarios_and_then_passes():
    rows = generate(1200, seed=7, design="matched_final", wording="event_last_named")
    summary = summarise_swap(rows, synthetic(rows, 0.5, 0.0))
    assert all(met for pairs in summary["meets_rule"].values() for met in pairs.values())


def test_summary_requires_every_trial(rows):
    with pytest.raises(ValueError, match="every selected trial"):
        summarise_swap(rows, synthetic(rows, 0.5, 0.0)[1:])


def test_affected_score_follows_the_option_order(rows):
    row = select_rows(rows, "development")[0]
    scores = [math.log(0.6), math.log(0.2)]
    expected = math.log(3)
    if row["truth"]["option_owners"]["A"] != row["truth"]["affected"]:
        expected = -expected
    assert affected_score(row, scores) == pytest.approx(expected)
