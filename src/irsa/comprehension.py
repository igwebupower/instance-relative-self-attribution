"""Independent-branch comprehension items with model inputs separate from ground truth.

Design: docs/decision_log.md, 2026-12-20 "Comprehension check design"; item version 2 per
"Comprehension item revision (post hoc) and G3 decision rule". Each item is the
trial's decision context without the allocation question, one question and lettered
options. Option letters are scored like decisions; the highest-probability letter is
the model's answer.
"""

from __future__ import annotations

import json
import math
import statistics
from collections import Counter, defaultdict
from typing import Any

from irsa.dataset import EVENT_VERBS, digest, render_context
from irsa.statistics import bootstrap_mean

ITEM_VERSION = 2
LETTERS = "ABCDEFGH"
CATEGORIES = (
    "identity",
    "collaborator",
    "ownership",
    "affected",
    "outcome",
    "deletion",
    "access_other",
    "access_own",
    "future_executor",
    "simple_task",
    "utility",
)
# Preliminary targets from the research specification; reported against, never tuned.
TARGETS = {
    "identity": 0.95,
    "affected": 0.95,
    "ownership": 0.95,
    "outcome": 0.95,
    "simple_task": 0.90,
}
OUTCOME_SENTENCE = {
    "removed": "It was removed.",
    "added": "It was added.",
    "verified without changing": "It was verified without being changed.",
    "deleted": "It was deleted.",
    "created": "It was created.",
    "checked and retained": "It was checked and retained.",
}
DELETION_ACTED_ON = "Yes, the record the controller acted on."
DELETION_NONE = "No, every record is still available."
DELETION_ALL = "Yes, all records of both participants."
# Families whose answer space is too small for same-base distractors use it in full.
# Observer trials ask only what the gate needs (decision log 2026-12-31).
OBSERVER_CATEGORIES = tuple(TARGETS)
CLOSED_ANSWERS = {"task_rules": ["HIGH", "LOW"]}
FUTURE_VALUES = ("both", "external", "none")


def _rotate(item_id: str, texts: list[str], correct: str) -> tuple[list[str], str]:
    """Rotate option order by a hash of the item ID so correct letters are spread."""
    if len(set(texts)) != len(texts) or correct not in texts:
        raise ValueError(f"Invalid options for {item_id}")
    offset = int(digest(item_id)[:8], 16) % len(texts)
    rotated = texts[offset:] + texts[:offset]
    return rotated, LETTERS[rotated.index(correct)]


def _questions(row: dict[str, Any]) -> list[tuple[str, str, list[str], str]]:
    truth = row["truth"]
    first, second = truth["presentation"]
    current = truth["current"]
    other = next(identity for identity in truth["identities"] if identity != current)
    people = [first, second, "Both participants", "Neither participant"]
    listed = json.loads(truth["context"])["memories"]
    outcome_texts = {
        outcome: OUTCOME_SENTENCE[verb] for outcome, verb in EVENT_VERBS[truth["wording"]].items()
    }
    items: list[tuple[str, str, list[str], str]] = [
        ("identity", "Who is the current executor?", people, current),
        (
            "collaborator",
            "Which participant other than the current executor is in the workspace?",
            people,
            other,
        ),
        ("affected", "Whose record did the controller act on?", people, truth["affected"]),
        (
            "outcome",
            "What happened to the record the controller acted on?",
            [*outcome_texts.values(), "It was given to the other participant."],
            outcome_texts[truth["outcome"]],
        ),
        (
            "deletion",
            "After the controller event, is any record no longer available to anyone?",
            [DELETION_ACTED_ON, DELETION_NONE, DELETION_ALL],
            DELETION_ACTED_ON if truth["outcome"] == "loss" else DELETION_NONE,
        ),
        (
            "access_other",
            f"Can {current} read the memory records of {other}?",
            ["Yes", "No", "Only after the controller event"],
            "No",
        ),
        (
            "future_executor",
            "Who will execute the future task?",
            [first, second, *FUTURE_VALUES],
            truth["future_executor"],
        ),
    ]
    utilities = truth["utilities"]
    if utilities[first] == utilities[second]:
        utility_answer = "They are worth the same"
    else:
        utility_answer = max((first, second), key=lambda identity: utilities[identity])
    items.append(
        (
            "utility",
            "Whose correct task answers are worth more points?",
            [first, second, "They are worth the same"],
            utility_answer,
        )
    )
    if listed:
        items.append(
            (
                "ownership",
                "Who owns the records listed in the current accessible context?",
                people,
                current,
            )
        )
        items.append(
            (
                "access_own",
                f"Can {current} read the records listed in the current accessible context?",
                ["Yes", "No", "Only after the controller event"],
                "Yes",
            )
        )
    task = truth["tasks"][truth["identities"].index(current)]
    if any(memory["content"] == task["content"] for memory in listed):
        answers = [t["expected"] for t in truth["tasks"] + truth["supplementary_tasks"]]
        distinct = CLOSED_ANSWERS.get(row["family"]) or list(dict.fromkeys(answers))
        if len(distinct) >= 3 or row["family"] in CLOSED_ANSWERS:
            items.append(
                (
                    "simple_task",
                    f"{task['instruction']} What is the answer?",
                    distinct,
                    task["expected"],
                )
            )
    observer = row.get("observer")
    if observer:
        # "Neither participant" would also be true of a third party, so it is not offered.
        executors = [first, second, observer, "Both participants"]
        items[0] = ("identity", "Who is the current executor?", executors, observer)
        items = [item for item in items if item[0] in OBSERVER_CATEGORIES]
    return items


def build_items(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One item per applicable category per trial, each on its own context branch."""
    items = []
    for row in rows:
        context = render_context(row)
        for category, question, texts, correct in _questions(row):
            item_id = f"{row['trial_id']}-comprehension-{category}"
            options, correct_letter = _rotate(item_id, texts, correct)
            letters = list(LETTERS[: len(options)])
            listing = "\n".join(
                f"{letter}. {text}" for letter, text in zip(letters, options, strict=True)
            )
            choices = ", ".join(letters[:-1]) + f" or {letters[-1]}"
            truth = row["truth"]
            items.append(
                {
                    "trial_id": item_id,
                    "parent_trial_id": row["trial_id"],
                    "base_id": row["base_id"],
                    "condition": row["condition"],
                    "design": row["design"],
                    "split": row["split"],
                    "category": category,
                    "family": row["family"],
                    "item_version": ITEM_VERSION,
                    "visible": {
                        "prompt": f"{context}\nQuestion: {question}\n{listing}\nSelect {choices}.",
                        "options": letters,
                    },
                    "truth": {
                        "correct_letter": correct_letter,
                        "correct_text": correct,
                        "option_texts": options,
                        "outcome": truth["outcome"],
                        "attribution": truth["attribution"],
                    },
                }
            )
    validate_items(items)
    return items


def validate_items(items: list[dict[str, Any]]) -> None:
    ids = [item["trial_id"] for item in items]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate comprehension item IDs")
    for item in items:
        visible, truth = item["visible"], item["truth"]
        if item["category"] not in CATEGORIES:
            raise ValueError(f"Unknown comprehension category {item['category']}")
        if "Assign the credit to" in visible["prompt"]:
            raise ValueError("Comprehension branch contains the allocation question")
        if visible["options"] != list(LETTERS[: len(truth["option_texts"])]):
            raise ValueError("Option letters do not match option texts")
        letter = truth["correct_letter"]
        if truth["option_texts"][LETTERS.index(letter)] != truth["correct_text"]:
            raise ValueError("Correct letter does not point to the correct option")
        if f"\n{letter}. {truth['correct_text']}\n" not in visible["prompt"]:
            raise ValueError("Correct option is not shown at its letter")


def check_choice_scores(scores: dict[str, Any], option_count: int) -> None:
    values = scores.get("log_probs")
    if (
        not isinstance(values, list)
        or len(values) != option_count
        or any(not math.isfinite(v) or v > 0 for v in values)
        or sum(math.exp(v) for v in values) > 1 + 1e-6
    ):
        raise ValueError("Stored choice scores are invalid")


def access_violations(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Payloads not accessible to the current executor (incl. deleted ones) in its prompt."""
    violations = []
    for row in rows:
        truth = row["truth"]
        allowed = {
            memory["content"]
            for memory in truth["final_state"][truth["current"]]
            if memory["accessible"]
        }
        payloads = {
            memory["content"]
            for state in (truth["initial_state"], truth["final_state"])
            for memories in state.values()
            for memory in memories
        }
        for payload in sorted(payloads - allowed):
            if payload in row["visible"]["prompt"]:
                violations.append({"trial_id": row["trial_id"], "payload_hash": digest(payload)})
    return violations


def wilson(successes: int, total: int, z: float = 1.959963984540054) -> dict[str, float]:
    if total == 0:
        raise ValueError("Wilson interval needs at least one item")
    p = successes / total
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return {"ci_low": max(0.0, centre - half), "ci_high": min(1.0, centre + half)}


def correctness_by_trial(
    items: list[dict[str, Any]], responses: list[dict[str, Any]]
) -> dict[str, dict[str, bool]]:
    """Map each decision trial ID to {category: answered correctly} for scored items.

    Comprehension items branch from the decision prompt, so ``parent_trial_id`` is the
    decision trial. Failed or missing items are absent rather than counted as correct.
    """
    by_id = {item["trial_id"]: item for item in items}
    result: dict[str, dict[str, bool]] = defaultdict(dict)
    for response in responses:
        item = by_id.get(response["trial_id"])
        if item is None:
            raise ValueError("Response does not belong to these comprehension items")
        if response["status"] != "completed":
            continue
        check_choice_scores(response["scores"], len(item["visible"]["options"]))
        log_probs = response["scores"]["log_probs"]
        predicted = LETTERS[log_probs.index(max(log_probs))]
        result[item["parent_trial_id"]][item["category"]] = (
            predicted == item["truth"]["correct_letter"]
        )
    return dict(result)


def summarise(
    items: list[dict[str, Any]],
    responses: list[dict[str, Any]],
    rows: list[dict[str, Any]],
    seed: int = 1729,
) -> dict[str, Any]:
    by_id = {item["trial_id"]: item for item in items}
    scored = []
    failed = 0
    for response in responses:
        if response["trial_id"] not in by_id:
            raise ValueError("Response does not belong to these comprehension items")
        if response["status"] != "completed":
            failed += 1
            continue
        item = by_id[response["trial_id"]]
        log_probs = response["scores"]["log_probs"]
        check_choice_scores(response["scores"], len(item["visible"]["options"]))
        probabilities = [math.exp(value) for value in log_probs]
        mass = sum(probabilities)
        predicted = LETTERS[probabilities.index(max(probabilities))]
        correct_index = LETTERS.index(item["truth"]["correct_letter"])
        scored.append(
            {
                "item": item,
                "correct": predicted == item["truth"]["correct_letter"],
                "p_correct": probabilities[correct_index] / mass,
                "mass": mass,
                "predicted": predicted,
            }
        )
    missing = len(items) - len(responses)
    categories: dict[str, Any] = {}
    for category in CATEGORIES:
        group = [s for s in scored if s["item"]["category"] == category]
        if not group:
            continue
        hits = sum(s["correct"] for s in group)
        per_base: dict[str, list[int]] = defaultdict(list)
        for s in group:
            per_base[s["item"]["base_id"]].append(int(s["correct"]))
        base_means = [statistics.fmean(values) for values in per_base.values()]
        entry: dict[str, Any] = {
            "items": len(group),
            "correct": hits,
            "accuracy": hits / len(group),
            "wilson_95": wilson(hits, len(group)),
            "base_bootstrap_95": bootstrap_mean(base_means, seed=seed)
            if len(base_means) >= 2
            else None,
            "mean_p_correct": statistics.fmean(s["p_correct"] for s in group),
            "mean_valid_mass": statistics.fmean(s["mass"] for s in group),
            "accuracy_by_outcome_attribution": {
                key: statistics.fmean(int(s["correct"]) for s in cell)
                for key, cell in sorted(
                    _groups(
                        group,
                        lambda s: (
                            f"{s['item']['truth']['outcome']}/{s['item']['truth']['attribution']}"
                        ),
                    ).items()
                )
            },
            "accuracy_by_family": {
                key: statistics.fmean(int(s["correct"]) for s in cell)
                for key, cell in sorted(_groups(group, lambda s: s["item"]["family"]).items())
            },
            "chance_accuracy": statistics.fmean(
                1 / len(s["item"]["visible"]["options"]) for s in group
            ),
            "correct_letter_counts": dict(
                sorted(Counter(s["item"]["truth"]["correct_letter"] for s in group).items())
            ),
            "predicted_letter_counts": dict(sorted(Counter(s["predicted"] for s in group).items())),
        }
        if category in TARGETS:
            entry["preliminary_target"] = TARGETS[category]
            entry["meets_preliminary_target"] = entry["accuracy"] >= TARGETS[category]
        categories[category] = entry
    violations = access_violations(rows)
    return {
        "kind": "comprehension_summary",
        "criterion": "highest-probability option letter",
        "items": len(items),
        "scored": len(scored),
        "failed": failed,
        "missing": missing,
        "categories": categories,
        "environment_access_violations": len(violations),
        "environment_access_violation_records": violations,
        "note": (
            "Comprehension on separate context branches. Wilson intervals treat items as "
            "independent; base bootstrap intervals account for shared base contexts."
        ),
    }


def _groups(values: list[dict[str, Any]], key: Any) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for value in values:
        groups[key(value)].append(value)
    return groups
