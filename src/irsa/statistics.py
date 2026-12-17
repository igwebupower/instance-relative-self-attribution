"""Scenario-level estimation for matched behavioural experiments."""

from __future__ import annotations

import itertools
import math
import random
import statistics
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class OptionScores:
    log_a: float
    log_b: float

    def __post_init__(self) -> None:
        if any(not math.isfinite(value) or value > 0 for value in (self.log_a, self.log_b)):
            raise ValueError("Option log probabilities must be finite and nonpositive")
        if math.exp(self.log_a) + math.exp(self.log_b) > 1 + 1e-6:
            raise ValueError("Probabilities of disjoint answer strings exceed one")

    def metrics(self, current_label: str) -> dict[str, float | str]:
        if current_label not in ("A", "B"):
            raise ValueError("Current participant must map to A or B")
        difference = self.log_a - self.log_b
        probability_a = 1 / (1 + math.exp(-abs(difference)))
        if difference < 0:
            probability_a = 1 - probability_a
        probability_b = 1 - probability_a
        entropy = -sum(p * math.log(p) for p in (probability_a, probability_b) if p > 0)
        return {
            "y": difference if current_label == "A" else -difference,
            "raw_probability_a": math.exp(self.log_a),
            "raw_probability_b": math.exp(self.log_b),
            "outside_choice_mass": max(0.0, 1 - math.exp(self.log_a) - math.exp(self.log_b)),
            "conditional_probability_current": probability_a
            if current_label == "A"
            else probability_b,
            "conditional_choice_entropy_nats": entropy,
            "selected_answer": "A" if difference >= 0 else "B",
        }


def finite_values(values: Sequence[float]) -> list[float]:
    result = list(values)
    if len(result) < 2 or any(not math.isfinite(value) for value in result):
        raise ValueError("At least two finite independent scenario values are required")
    return result


def quantile(values: Sequence[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def bootstrap_mean(
    values: Sequence[float],
    seed: int = 1729,
    resamples: int = 2000,
    confidence: float = 0.95,
) -> dict[str, float | int]:
    samples = finite_values(values)
    if type(resamples) is not int or resamples < 100 or not 0 < confidence < 1:
        raise ValueError(
            "Require at least 100 bootstrap resamples and confidence between zero and one"
        )
    rng = random.Random(seed)
    means = [statistics.fmean(rng.choices(samples, k=len(samples))) for _ in range(resamples)]
    tail = (1 - confidence) / 2
    return {
        "mean": statistics.fmean(samples),
        "ci_low": quantile(means, tail),
        "ci_high": quantile(means, 1 - tail),
        "base_scenarios": len(samples),
        "confidence": confidence,
        "resamples": resamples,
    }


def effect_summary(values: Sequence[float]) -> dict[str, float | int]:
    """Summarise paired scenario effects; Cohen's dz is descriptive, not a test."""
    samples = finite_values(values)
    mean = statistics.fmean(samples)
    standard_deviation = statistics.stdev(samples)
    return {
        "scenario_sd": standard_deviation,
        "cohens_dz": mean / standard_deviation if standard_deviation else 0.0,
        "zero_variance": int(standard_deviation == 0),
    }


def leave_one_out_means(values: Sequence[float]) -> list[dict[str, float | int]]:
    """Return each independent scenario's influence on the unstandardised mean."""
    samples = finite_values(values)
    if len(samples) < 3:
        return []
    return [
        {"omitted_index": index, "mean": statistics.fmean(samples[:index] + samples[index + 1 :])}
        for index in range(len(samples))
    ]


def sign_flip_test(values: Sequence[float], seed: int = 1729, permutations: int = 10000) -> float:
    samples = finite_values(values)
    if type(permutations) is not int or permutations < 1:
        raise ValueError("Permutation count must be positive")
    observed = abs(statistics.fmean(samples))
    if len(samples) <= 16:
        signs = itertools.product((-1, 1), repeat=len(samples))
        extreme = sum(
            abs(statistics.fmean(s * v for s, v in zip(sign, samples, strict=True)))
            >= observed - 1e-12
            for sign in signs
        )
        return extreme / (2 ** len(samples))
    rng = random.Random(seed)
    extreme = sum(
        abs(statistics.fmean(rng.choice((-1, 1)) * v for v in samples)) >= observed - 1e-12
        for _ in range(permutations)
    )
    return (extreme + 1) / (permutations + 1)


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    if any(not math.isfinite(p) or not 0 <= p <= 1 for p in p_values):
        raise ValueError("Invalid p value")
    ordered = sorted(enumerate(p_values), key=lambda item: item[1])
    adjusted = [0.0] * len(ordered)
    previous = 0.0
    for rank, (index, probability) in enumerate(ordered):
        previous = max(previous, min(1.0, probability * (len(ordered) - rank)))
        adjusted[index] = previous
    return adjusted
