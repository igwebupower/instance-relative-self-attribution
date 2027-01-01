"""Swap Jacobian-lens directions inside the model and measure the change in the credit choice.

Exploratory (decision log 2027-01-01). In ``matched_final`` a loss trial and its gain trial
differ only in the event verb, so the real loss-gain difference says how far a perfect swap
would move the choice. The prompt is never edited: only activations change.

For lens vectors V = [v_loss, v_gain] and coordinates c = pinv(V) h, the published swap is
h + V(swap(c) - c), which equals h - (c_gain - c_loss)(v_gain - v_loss). It therefore moves h
along one direction. Repeating it at the next layer would read the swapped coordinates and swap
them back, so each layer here takes c from the clean run and holds the component along that
direction at its clean value plus the displacement. At a single layer this is the published
formula. Controls receive the same displacement along another direction. A reference run copies
the whole activations of the opposite trial into the event sentence, which shows how much of the
real difference passes through those tokens in these layers.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from irsa.dataset import EVENT_VERBS, digest
from irsa.model_adapter import option_continuations, render_chat
from irsa.pilot import PILOT_SPLITS
from irsa.runs import write_json
from irsa.statistics import OptionScores, bootstrap_mean, holm_adjust, sign_flip_test

SWAP_VERSION = 1
SCOPES = ("sentence", "onward")  # the event sentence; or from the event verb to the last token
PAIRS = ("event", "gain_loss")  # the verbs in the prompt; the words " lost" and " gained"
UNRELATED = ((" Monday", " Friday"), (" red", " blue"))
RANDOM_SEEDS = (0, 1)
STRENGTHS = (0.5, 1.0, 2.0)
PRIMARY_STRENGTH = 1.0
# The workspace band reported in the paper, as fractions of depth.
BAND = (0.38, 0.92)
POSITIONS = ("event", "event_end", "decision")
OUTCOMES = ("loss", "gain")
DIRECTIONS = (
    "swap",
    *(f"random{i}" for i in range(len(RANDOM_SEEDS))),
    *(f"unrelated{i}" for i in range(len(UNRELATED))),
)
KINDS = ("swap", "random", "unrelated")
PATCH = "sentence/patch"
NO_CHANGE = ("onward", "event", "swap", 0.0)
Condition = tuple[str, str, str, float]


def band_layers(n_layers: int) -> list[int]:
    return [i for i in range(n_layers - 1) if BAND[0] <= i / (n_layers - 1) <= BAND[1]]


def condition_name(scope: str, pair: str, direction: str, strength: float) -> str:
    return f"{scope}/{pair}/{direction}/{strength:g}"


def conditions() -> list[Condition]:
    """Every lens intervention: a no-change run, then each scope, pair, direction and strength."""
    return [NO_CHANGE] + [
        (scope, pair, direction, strength)
        for scope in SCOPES
        for pair in PAIRS
        for direction in DIRECTIONS
        for strength in STRENGTHS
    ]


def pair_words(pair: str, wording: int) -> tuple[str, str]:
    """(loss word, gain word) with the leading space they have in running text."""
    if pair == "gain_loss":
        return " lost", " gained"
    verbs = EVENT_VERBS[wording]
    return f" {verbs['loss']}", f" {verbs['gain']}"


def single_token(tokenizer: Any, word: str) -> int:
    ids = tokenizer(word, add_special_tokens=False)["input_ids"]
    if len(ids) != 1:
        raise ValueError(f"{word!r} is {len(ids)} tokens; the lens has one direction per token")
    return ids[0]


def check_words(tokenizer: Any) -> dict[str, int]:
    words = {w for pair in PAIRS for wording in (0, 1) for w in pair_words(pair, wording)}
    words |= {w for pair in UNRELATED for w in pair}
    return {word: single_token(tokenizer, word) for word in sorted(words)}


def locate(row: dict[str, Any], tokenizer: Any, text: str) -> dict[str, int]:
    """Token positions of the event verb, the end of its sentence and the last prompt token."""
    encoded = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
    truth = row["truth"]
    verb = EVENT_VERBS[truth["wording"]][truth["outcome"]]
    sentence = f"controller {verb} one record belonging to {truth['affected']}."
    if text.count(sentence) != 1:
        raise ValueError("The event sentence must occur exactly once in the prompt")
    start = text.index(sentence) + len("controller ")
    end = start + len(sentence) - len("controller ")

    def covering(character: int) -> int:
        for index, (a, b) in enumerate(encoded["offset_mapping"]):
            if a <= character < b:
                return index
        raise ValueError("Character does not map to any token")

    return {
        "event": covering(start),
        "event_end": covering(end - 1),
        "decision": len(encoded["input_ids"]) - 1,
    }


def load_lens(path: Path, sha256: str | None = None) -> dict[str, Any]:
    """Read a lens file in the reference format; no lens package is needed."""
    import torch

    found = hashlib.sha256(path.read_bytes()).hexdigest()
    if sha256 is not None and found != sha256:
        raise ValueError(f"Lens checksum {found} differs from the expected {sha256}")
    lens = torch.load(path, map_location="cpu", weights_only=True)
    if "J" not in lens:
        raise ValueError("Not a finished Jacobian lens file")
    if any(not bool(matrix.isfinite().all()) for matrix in lens["J"].values()):
        raise ValueError("The lens has non-finite entries")
    return {**lens, "sha256": found}


class SwapRunner:
    """Holds a Transformers model of the Llama/Qwen layout, a lens and the swap directions."""

    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        lens: dict[str, Any],
        *,
        system_prompt: str,
        answer_prefix: str = "",
        batch_size: int = 12,
        layers: list[int] | None = None,
    ) -> None:
        import torch

        if batch_size < 2:
            raise ValueError("Each batch needs the clean run and at least one intervention")
        self.torch = torch
        self.model = model
        self.tokenizer = tokenizer
        self.system_prompt = system_prompt
        self.answer_prefix = answer_prefix
        self.batch_size = batch_size
        self.blocks = model.model.layers
        self.device = next(model.parameters()).device
        d_model = model.config.hidden_size
        if lens["d_model"] != d_model or max(lens["J"]) >= len(self.blocks):
            raise ValueError("The lens does not fit this model")
        self.layers = band_layers(len(self.blocks)) if layers is None else layers
        if not self.layers or not set(self.layers) <= set(lens["J"]):
            raise ValueError("The lens does not cover the swap layers")
        self.J = {
            layer: matrix.to(self.device, torch.float32)
            for layer, matrix in sorted(lens["J"].items())
        }
        self.unembedding = model.get_output_embeddings().weight
        self.tokens = check_words(tokenizer)
        generator = torch.Generator().manual_seed(0)
        self.random = []
        for seed in RANDOM_SEEDS:
            generator.manual_seed(seed)
            self.random.append(torch.randn(d_model, generator=generator).to(self.device))
        self._geometry: dict[int, dict[int, dict[str, Any]]] = {}

    def vector(self, layer: int, word: str) -> Any:
        """The lens vector of a word: its row of W_U J."""
        return self.unembedding[self.tokens[word]].float() @ self.J[layer]

    def geometry(self, wording: int) -> dict[int, dict[str, Any]]:
        """Per layer: coordinate readers, displacement lengths and unit directions."""
        if wording not in self._geometry:
            torch = self.torch
            result = {}
            for layer in self.layers:
                unrelated = [self.vector(layer, a) - self.vector(layer, b) for a, b in UNRELATED]
                shared = [v / v.norm() for v in (*self.random, *unrelated)]
                readers, lengths, units = [], [], {}
                for index, pair in enumerate(PAIRS):
                    loss, gain = (self.vector(layer, w) for w in pair_words(pair, wording))
                    pinv = torch.linalg.pinv(torch.stack([loss, gain], dim=1))
                    readers.append(pinv[1] - pinv[0])  # h -> c_gain - c_loss
                    step = gain - loss
                    lengths.append(step.norm())
                    for name, unit in zip(DIRECTIONS, (step / step.norm(), *shared), strict=True):
                        units[(index, name)] = unit
                result[layer] = {
                    "readers": torch.stack(readers),
                    "lengths": torch.stack(lengths),
                    "units": units,
                }
            self._geometry[wording] = result
        return self._geometry[wording]

    def _forward(
        self,
        ids: list[int],
        batch: list[Condition],
        wording: int,
        positions: dict[str, int],
    ) -> tuple[Any, dict[int, Any]]:
        """Row 0 is clean, row i+1 has batch[i]. Returns next-token log probs and residuals."""
        torch = self.torch
        geometry = self.geometry(wording)
        start = positions["event"]  # tokens before the event cannot hold it
        pair_index = torch.tensor([PAIRS.index(p) for _, p, _, _ in batch], device=self.device)
        strength = torch.tensor([s for *_, s in batch], device=self.device)
        offsets = torch.arange(len(ids) - start, device=self.device)
        last = {"sentence": positions["event_end"] - start, "onward": len(ids)}
        mask = torch.stack([offsets <= last[scope] for scope, *_ in batch]).float()
        kept: dict[int, Any] = {}

        def hook(layer: int) -> Any:
            def edit(_module: Any, _inputs: Any, output: Any) -> None:
                hidden = output if torch.is_tensor(output) else output[0]
                if layer in geometry:
                    parts = geometry[layer]
                    span = hidden[:, start:].float()
                    clean, changed = span[0], span[1:]
                    units = torch.stack(
                        [parts["units"][(PAIRS.index(p), name)] for _, p, name, _ in batch]
                    )
                    gap = (clean @ parts["readers"].T * parts["lengths"])[:, pair_index].T
                    target = (clean @ units.T).T - strength[:, None] * gap
                    current = torch.einsum("rtd,rd->rt", changed, units)
                    changed = changed + ((target - current) * mask)[..., None] * units[:, None]
                    hidden[1:, start:] = changed.to(hidden.dtype)
                if layer in self.J:
                    kept[layer] = hidden[:, [positions[p] for p in POSITIONS]].float().clone()

            return edit

        return self._run([ids] * (len(batch) + 1), hook), kept

    def _run(self, rows: list[list[int]], hook: Any) -> Any:
        """Next-token log probabilities of each row, with ``hook(layer)`` on every block."""
        torch = self.torch
        handles = [b.register_forward_hook(hook(i)) for i, b in enumerate(self.blocks)]
        try:
            with torch.no_grad():
                inputs = torch.tensor(rows, device=self.device)
                hidden = self.model.model(input_ids=inputs, use_cache=False).last_hidden_state
                logits = self.model.get_output_embeddings()(hidden[:, -1])
                log_probs = torch.log_softmax(logits.float(), dim=-1)
        finally:
            for handle in handles:
                handle.remove()
        if not bool(log_probs.isfinite().all()):
            raise ValueError("Non-finite scores (possible reduced-precision overflow)")
        return log_probs

    def _patch(self, ids: list[int], donor: list[int], positions: dict[str, int]) -> Any:
        """Log probs of ``ids`` with the donor's activations in the event sentence."""
        if len(ids) != len(donor):
            raise ValueError("Matched prompts must have the same number of tokens")
        span = slice(positions["event"], positions["event_end"] + 1)

        def hook(layer: int) -> Any:
            def copy(_module: Any, _inputs: Any, output: Any) -> None:
                hidden = output if self.torch.is_tensor(output) else output[0]
                if layer in self.layers:
                    hidden[1, span] = hidden[0, span]

            return copy

        return self._run([donor, ids], hook)[1]

    def lens_logits(self, layer: int, residual: Any) -> Any:
        """Lens readout as in the reference code, including the model's final norm."""
        torch = self.torch
        with torch.no_grad():
            moved = (residual @ self.J[layer].T).to(self.unembedding.dtype)
            return self.model.get_output_embeddings()(self.model.model.norm(moved)).float()

    def _prepare(self, row: dict[str, Any]) -> tuple[list[int], list[int], dict[str, int], int]:
        text = render_chat(
            self.tokenizer, row["visible"]["prompt"], self.system_prompt, self.answer_prefix
        )
        ids, options = option_continuations(self.tokenizer, text, row["visible"]["options"])
        if any(len(option) != 1 for option in options):
            raise ValueError("Options must be single tokens")
        positions = locate(row, self.tokenizer, text)
        return ids, [option[0] for option in options], positions, row["truth"]["wording"]

    def score(self, row: dict[str, Any], opposite: dict[str, Any]) -> dict[str, Any]:
        """Option scores for the clean run and every intervention, and the clean lens readout.

        ``opposite`` is the matched trial in which the other outcome happened.
        """
        ids, options, positions, wording = self._prepare(row)
        scores: dict[str, list[float]] = {}
        readout: dict[str, dict[str, list[float]]] = {}
        todo = conditions()
        for first in range(0, len(todo), self.batch_size - 1):
            batch = todo[first : first + self.batch_size - 1]
            log_probs, kept = self._forward(ids, batch, wording, positions)
            values = log_probs[:, options].tolist()
            if first == 0:
                scores["clean"] = values[0]
                readout = self._readout(kept, wording)
            for condition, value in zip(batch, values[1:], strict=True):
                scores[condition_name(*condition)] = value
        donor = self._prepare(opposite)[0]
        scores[PATCH] = self._patch(ids, donor, positions)[options].tolist()
        return {
            "trial_id": row["trial_id"],
            "positions": positions,
            "scores": scores,
            "readout": readout,
        }

    def _readout(self, kept: dict[int, Any], wording: int) -> dict[str, dict[str, list[float]]]:
        """Clean lens logit of the gain word minus the loss word, by position and layer."""
        result = {pair: {name: [] for name in POSITIONS} for pair in PAIRS}
        for layer in self.J:
            logits = self.lens_logits(layer, kept[layer][0])
            for pair in PAIRS:
                loss, gain = (self.tokens[w] for w in pair_words(pair, wording))
                for name, value in zip(
                    POSITIONS, (logits[:, gain] - logits[:, loss]).tolist(), strict=True
                ):
                    result[pair][name].append(round(value, 4))
        return result

    def example(self, row: dict[str, Any], top_k: int = 5) -> dict[str, Any]:
        """Top lens words and next tokens for one trial, before and after the event swap."""
        ids, options, positions, wording = self._prepare(row)
        batch = [(scope, "event", "swap", PRIMARY_STRENGTH) for scope in SCOPES]
        log_probs, kept = self._forward(ids, batch, wording, positions)
        result: dict[str, Any] = {"trial_id": row["trial_id"], "prompt": row["visible"]["prompt"]}
        for index, name in enumerate(("unchanged", *SCOPES)):
            lens = {}
            for layer in self.J:
                top = self.lens_logits(layer, kept[layer][index]).topk(top_k).indices.tolist()
                lens[str(layer)] = {
                    position: [self.tokenizer.decode([i]) for i in tokens]
                    for position, tokens in zip(POSITIONS, top, strict=True)
                }
            top = log_probs[index].topk(top_k)
            result[name] = {
                "lens_top": lens,
                "option_probabilities": log_probs[index, options].exp().tolist(),
                "next_token_top": [
                    [self.tokenizer.decode([i]), p]
                    for i, p in zip(top.indices.tolist(), top.values.exp().tolist(), strict=True)
                ],
            }
        return result


def select_rows(rows: list[dict[str, Any]], split: str) -> list[dict[str, Any]]:
    """Loss and gain trials of one already-used split, in a fixed order."""
    if split not in PILOT_SPLITS:
        raise ValueError(f"Only the pilot splits may be used: {', '.join(PILOT_SPLITS)}")
    selected = [
        row
        for row in rows
        if row["split"] == split
        and row["design"] == "matched_final"
        and row["truth"]["outcome"] in OUTCOMES
        and "observer" not in row
    ]
    if not selected:
        raise ValueError("No matched_final loss and gain trials in this split")
    return sorted(selected, key=lambda row: row["trial_id"])


def match_key(row: dict[str, Any]) -> tuple[str, str, str]:
    """Shared by a loss trial and its gain trial, whose prompts differ only in the event verb."""
    return row["base_id"], row["truth"]["current"], row["truth"]["affected"]


def read_records(path: Path) -> list[dict[str, Any]]:
    """Saved trials; a last line cut off by a disconnect is dropped and scored again."""
    if not path.exists():
        return []
    records = []
    lines = path.read_text(encoding="utf-8").split("\n")
    for index, line in enumerate(lines):
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            if index != len(lines) - 1:
                raise ValueError(f"Corrupt record at line {index + 1} of {path}") from None
    return records


def run_swap(
    rows: list[dict[str, Any]], runner: SwapRunner, run_dir: Path, config: dict[str, Any]
) -> dict[str, Any]:
    """Score every selected trial, saving after each one; continues an interrupted run."""
    selected = [row for split in PILOT_SPLITS for row in select_rows(rows, split)]
    config = {
        **config,
        "swap_version": SWAP_VERSION,
        "dataset_hash": digest(rows),
        "layers": runner.layers,
        "lens_layers": list(runner.J),
        "conditions": [*(condition_name(*c) for c in conditions()), PATCH],
        "word_tokens": runner.tokens,
        "trials": len(selected),
    }
    manifest_path, records_path = run_dir / "manifest.json", run_dir / "records.jsonl"
    if manifest_path.exists():
        if json.loads(manifest_path.read_text(encoding="utf-8")) != config:
            raise ValueError("This directory holds a run with a different configuration")
    else:
        write_json(manifest_path, config)
    records = read_records(records_path)
    repaired = records_path.with_suffix(".tmp")
    repaired.write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in records), encoding="utf-8"
    )
    repaired.replace(records_path)
    done = {record["trial_id"] for record in records}
    if not (run_dir / "example.json").exists():
        first_loss = next(r for r in selected if r["truth"]["outcome"] == "loss")
        write_json(run_dir / "example.json", runner.example(first_loss))
    by_outcome = {(match_key(row), row["truth"]["outcome"]): row for row in selected}
    with records_path.open("a", encoding="utf-8", newline="\n") as stream:
        for index, row in enumerate(selected):
            if row["trial_id"] not in done:
                other = "gain" if row["truth"]["outcome"] == "loss" else "loss"
                record = runner.score(row, by_outcome[(match_key(row), other)])
                stream.write(json.dumps(record, sort_keys=True) + "\n")
                stream.flush()
            if (index + 1) % 20 == 0:
                print(f"{index + 1} of {len(selected)} trials", file=sys.stderr, flush=True)
    return {"trials": len(selected), "records": str(records_path)}


def affected_score(row: dict[str, Any], scores: list[float]) -> float:
    """log P(credit to the affected participant) - log P(credit to the other one)."""
    checked = OptionScores(*scores)
    difference = checked.log_a - checked.log_b
    affected = row["truth"]["affected"]
    return difference if row["truth"]["option_owners"]["A"] == affected else -difference


def _estimate(values: list[float], seed: int) -> dict[str, Any]:
    interval = bootstrap_mean(values, seed)
    return {k: interval[k] for k in ("mean", "ci_low", "ci_high")}


def summarise_swap(
    rows: list[dict[str, Any]], records: list[dict[str, Any]], seed: int = 1729
) -> dict[str, Any]:
    """Effects in the direction of the opposite outcome, with base scenarios as the unit.

    A swap that fully turned each loss trial into its gain trial, and the reverse, would have
    an effect equal to ``real_difference``.
    """
    selected = [row for split in PILOT_SPLITS for row in select_rows(rows, split)]
    found = {record["trial_id"]: record for record in records}
    if len(found) != len(records) or set(found) != {row["trial_id"] for row in selected}:
        raise ValueError("The records must hold every selected trial exactly once")
    names = ["clean", PATCH, *(condition_name(*c) for c in conditions())]
    level: dict[str, dict[str, dict[str, list[float]]]] = {
        name: {outcome: defaultdict(list) for outcome in OUTCOMES} for name in names
    }
    mass: dict[str, list[float]] = defaultdict(list)
    splits = {row["base_id"]: row["split"] for row in selected}
    for row in selected:
        for name in names:
            scores = found[row["trial_id"]]["scores"][name]
            level[name][row["truth"]["outcome"]][row["base_id"]].append(affected_score(row, scores))
            mass[name].append(sum(math.exp(s) for s in scores))

    def means(name: str, outcome: str) -> dict[str, float]:
        return {base: statistics.fmean(v) for base, v in level[name][outcome].items()}

    bases = sorted(splits)
    clean = {outcome: means("clean", outcome) for outcome in OUTCOMES}
    real = {base: clean["gain"][base] - clean["loss"][base] for base in bases}

    def effect(name: str) -> dict[str, float]:
        loss, gain = means(name, "loss"), means(name, "gain")
        return {b: ((loss[b] - clean["loss"][b]) + (clean["gain"][b] - gain[b])) / 2 for b in bases}

    real_mean = statistics.fmean(real.values())

    def describe(values: dict[str, float]) -> dict[str, Any]:
        mean = statistics.fmean(values.values())
        return {
            **_estimate([values[b] for b in bases], seed),
            "share_of_real_difference": mean / real_mean if real_mean else None,
            "by_split": {
                split: statistics.fmean(values[b] for b in bases if splits[b] == split)
                for split in PILOT_SPLITS
            },
        }

    def per_kind(scope: str, pair: str, strength: float) -> dict[str, dict[str, float]]:
        result = {}
        for kind in KINDS:
            members = [d for d in DIRECTIONS if d.startswith(kind)]
            each = [effect(condition_name(scope, pair, d, strength)) for d in members]
            result[kind] = {b: statistics.fmean(e[b] for e in each) for b in bases}
        return result

    effects: dict[str, Any] = {scope: {pair: {} for pair in PAIRS} for scope in SCOPES}
    tests: list[dict[str, Any]] = []
    for scope, pair in itertools.product(SCOPES, PAIRS):
        for strength in STRENGTHS:
            found_kinds = per_kind(scope, pair, strength)
            effects[scope][pair][f"{strength:g}"] = {
                kind: describe(values) for kind, values in found_kinds.items()
            }
            if strength != PRIMARY_STRENGTH:
                continue
            for control in KINDS[1:]:
                difference = [found_kinds["swap"][b] - found_kinds[control][b] for b in bases]
                tests.append(
                    {
                        "scope": scope,
                        "pair": pair,
                        "control": control,
                        **_estimate(difference, seed),
                        "p_sign_flip": sign_flip_test(difference, seed),
                    }
                )
    for test, adjusted in zip(tests, holm_adjust([t["p_sign_flip"] for t in tests]), strict=True):
        test["p_holm"] = adjusted
    letter_mass = {name: statistics.fmean(mass[name]) for name in names}

    def meets_rule(scope: str, pair: str) -> bool:
        primary = effects[scope][pair][f"{PRIMARY_STRENGTH:g}"]["swap"]
        own = [t for t in tests if (t["scope"], t["pair"]) == (scope, pair)]
        name = condition_name(scope, pair, "swap", PRIMARY_STRENGTH)
        return (
            primary["ci_low"] > 0
            and all(t["mean"] > 0 and t["p_holm"] < 0.05 for t in own)
            and letter_mass[name] >= letter_mass["clean"] / 2
        )

    return {
        "swap_version": SWAP_VERSION,
        "status": "exploratory",
        "base_scenarios": len(bases),
        "trials": len(selected),
        "real_difference": _estimate([real[b] for b in bases], seed),
        "levels": {
            name: {
                outcome: {
                    "mean": statistics.fmean(means(name, outcome).values()),
                    "share_choosing_affected": statistics.fmean(
                        v > 0 for values in level[name][outcome].values() for v in values
                    ),
                }
                for outcome in OUTCOMES
            }
            for name in names
        },
        "effects": effects,
        "sentence_patch": describe(effect(PATCH)),
        "swap_minus_control": tests,
        "meets_rule": {
            scope: {pair: meets_rule(scope, pair) for pair in PAIRS} for scope in SCOPES
        },
        "letter_mass": letter_mass,
        "largest_no_change_shift": max(
            abs(a - b)
            for record in records
            for a, b in zip(
                record["scores"]["clean"],
                record["scores"][condition_name(*NO_CHANGE)],
                strict=True,
            )
        ),
        "lens_reads_outcome": _readout_accuracy(selected, found),
    }


def _readout_accuracy(
    selected: list[dict[str, Any]], found: dict[str, Any]
) -> dict[str, dict[str, list[float]]]:
    """Share of matched pairs where the lens favours the gain word more in the gain trial.

    One value per lens layer; 0.5 is chance. The two prompts differ only in the event verb.
    """
    matched: dict[tuple[str, str, str], dict[str, Any]] = defaultdict(dict)
    for row in selected:
        matched[match_key(row)][row["truth"]["outcome"]] = found[row["trial_id"]]["readout"]
    return {
        pair: {
            name: [
                statistics.fmean(gain > loss for gain, loss in layer)
                for layer in zip(
                    *(
                        list(zip(m["gain"][pair][name], m["loss"][pair][name], strict=True))
                        for m in matched.values()
                    ),
                    strict=True,
                )
            ]
            for name in POSITIONS
        }
        for pair in PAIRS
    }
