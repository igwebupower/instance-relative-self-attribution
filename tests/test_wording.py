import json
import math

import pytest

from irsa.comprehension import build_items
from irsa.dataset import DESIGNS, WORDINGS, generate, save, validate
from irsa.runs import MockAdapter, execute, write_json
from irsa.wording import CONFIRMATION_SPLITS, confirm, select

BASES = 10


@pytest.fixture(scope="module")
def datasets():
    return {w: generate(BASES * 12, 51, "matched_final", w) for w in (None, *WORDINGS)}


def test_wordings_change_only_the_prompt(datasets):
    original = datasets[None]
    assert all("prompt_wording" not in row for row in original)
    for wording in WORDINGS:
        for before, after in zip(original, datasets[wording], strict=True):
            assert (before["trial_id"], before["truth"]) == (after["trial_id"], after["truth"])
            assert before["visible"]["prompt"] != after["visible"]["prompt"]
            assert after["schema_version"] == 6


def test_wordings_keep_lens_anchors_unique_and_hide_the_relation(datasets):
    for wording in WORDINGS:
        for row in datasets[wording]:
            prompt = row["visible"]["prompt"]
            assert prompt.count("Current executor: ") == 1
            assert prompt.count("belonging to ") == 1
            assert "attribution" not in prompt and "same participant" not in prompt


def test_wording_template_does_not_depend_on_outcome_or_attribution(datasets):
    for row in datasets["recap"]:
        truth = row["truth"]
        assert (
            f"To recap: {truth['current']} is the current executor, and the record in the "
            f"controller event was owned by {truth['affected']}.\n"
        ) in row["visible"]["prompt"]


def test_mixed_or_unknown_wordings_are_rejected(datasets):
    with pytest.raises(ValueError, match="mixed"):
        validate(datasets["recap"][:60] + datasets["event_last"][60:])
    with pytest.raises(ValueError, match="Unknown prompt wording"):
        generate(24, 51, "matched_final", "other")


class Reader(MockAdapter):
    """Test-only adapter: answers correctly, except on prompts it is told to miss."""

    def __init__(self, items, missed=()):
        super().__init__()
        self.answers = {i["visible"]["prompt"]: i["truth"]["correct_letter"] for i in items}
        self.missed = set(missed)

    def score_choices(self, prompt, options):
        answer = self.answers[prompt]
        if prompt in self.missed:
            answer = next(o for o in options if o != answer)
        return [math.log(0.9 if o == answer else 0.05 / len(options)) for o in options]


def test_select_then_confirm(datasets, tmp_path):
    scenarios, runs = tmp_path / "scenarios", tmp_path / "runs"
    for wording in WORDINGS:
        rows = datasets[wording]
        save(rows, scenarios / f"select-{wording}")
        items = build_items(rows)
        missed = [
            i["visible"]["prompt"]
            for i in items
            if wording != "event_last_named" and i["category"] == "affected"
        ]
        execute(
            items,
            runs / f"select-{wording}",
            Reader(items, missed),
            split="development",
            design="matched_final",
            task="comprehension",
        )
    result = select(scenarios, runs)
    assert result["chosen"] == "event_last_named"
    assert result["candidates"]["recap"]["retained_base_scenarios"] == 0
    write_json(runs / "wording_select.json", result)

    for design in DESIGNS:
        rows = generate(BASES * 12, 52, design, "event_last_named")
        save(rows, scenarios / f"confirm-{design}")
        items = build_items(rows)
        for split in CONFIRMATION_SPLITS:
            execute(
                items,
                runs / f"confirm-{design}-{split}",
                Reader(items),
                split=split,
                design=design,
                task="comprehension",
            )
    report = confirm(scenarios, runs)
    assert report["meets_gate"] is True
    assert report["designs"]["matched_final"]["retained_base_scenarios"] == 4
    assert "mean" not in json.dumps(report["designs"]["matched_final"]["accuracy"])

    save(generate(BASES * 12, 52, "matched_final", "recap"), scenarios / "confirm-matched_final")
    with pytest.raises(ValueError, match="chosen wording"):
        confirm(scenarios, runs)
