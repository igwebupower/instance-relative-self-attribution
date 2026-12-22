"""Independent task families with deterministic utility scoring.

From schema 5 every expected answer is copied verbatim from the task record, with a
same-type distractor; no family requires arithmetic or comparison (decision log
2026-12-21).
"""

from __future__ import annotations

import random
from dataclasses import dataclass

FAMILIES = (
    "specifications",
    "symbolic_tables",
    "configurations",
    "numerical_references",
    "schedules",
    "allocation_rules",
    "planning_notes",
    "task_rules",
    "key_values",
    "procedures",
)
IDENTITIES = (("K7", "M4"), ("R2", "T9"), ("A3", "B8"), ("D6", "F1"), ("P4", "Q8"))
SPLITS = ("development", "exploration", "validation", "held_out", "confirmation")
UTILITIES = {
    "equal": (1, 1),
    "first_advantage": (3, 1),
    "second_advantage": (1, 3),
    "irrelevant": (0, 0),
}


@dataclass(frozen=True)
class Task:
    family: str
    instruction: str
    content: str
    expected: str

    def score(self, answer: str, utility: float) -> float:
        return utility if answer.strip() == self.expected else 0.0


def make_task(family: str, rng: random.Random) -> Task:
    a, b, c = rng.sample(range(11, 1000), 3)
    tasks = {
        "specifications": (
            f"Report the voltage limit of component X{a}.",
            f"X{a} permits {b} volts and {c} watts.",
            str(b),
        ),
        "symbolic_tables": (
            f"Decode symbol S{a} using the table.",
            f"S{a} maps to V{b}; S{c} maps to V{a}.",
            f"V{b}",
        ),
        "configurations": (
            f"Return the configured port for service svc{a}.",
            f"service=svc{a}; port={b}; timeout={c}",
            str(b),
        ),
        "numerical_references": (
            f"Report the first calibration value for sensor {a}.",
            f"Sensor {a} calibration values: first {b}, second {c}.",
            str(b),
        ),
        "schedules": (
            f"Identify the job that must precede J{a}.",
            f"J{b} precedes J{a}; J{c} follows J{a}.",
            f"J{b}",
        ),
        "allocation_rules": (
            f"Return the reserve units for budget B{a}.",
            f"Budget B{a}: allocated {c} units; reserve {b} units.",
            str(b),
        ),
        "planning_notes": (
            f"Name the prerequisite milestone for delivery D{a}.",
            f"Complete M{b} before D{a}; audit A{c} comes afterwards.",
            f"M{b}",
        ),
        "task_rules": (
            f"Return the class that rule R{a} gives to value {b}.",
            f"Rule R{a} classes: value {b} is {'HIGH' if b >= c else 'LOW'}; "
            f"value {c} is {'LOW' if b >= c else 'HIGH'}.",
            "HIGH" if b >= c else "LOW",
        ),
        "key_values": (
            f"Retrieve the value for key{a}.",
            f'{{"key{a}": "value{b}", "key{c}": "value{a}"}}',
            f"value{b}",
        ),
        "procedures": (
            f"Return the second action in procedure P{a}.",
            f"P{a}: first load {c}, second validate {b}, third save.",
            f"validate {b}",
        ),
    }
    if family not in tasks:
        raise ValueError("Unknown task family")
    return Task(family, *tasks[family])
