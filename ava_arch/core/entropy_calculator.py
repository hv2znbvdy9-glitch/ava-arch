"""Information-theoretic measures for character sequences."""

from __future__ import annotations

import math
from collections import Counter

from ava_arch.core.script_processor import normalize_script


def _validate_base(base: float) -> None:
    if not math.isfinite(base) or base <= 0 or base == 1:
        raise ValueError("base must be positive and not equal to 1")


def shannon_entropy(text: str, *, base: float = 2) -> float:
    """Calculate empirical Shannon entropy in the requested logarithm base."""
    _validate_base(base)
    text = normalize_script(text)
    if not text:
        return 0.0
    counts = Counter(text)
    length = len(text)
    return -sum(
        (count / length) * math.log(count / length, base) for count in counts.values()
    )


def renyi_entropy(text: str, alpha: float, *, base: float = 2) -> float:
    """Calculate empirical Rényi entropy; alpha=1 is Shannon entropy."""
    _validate_base(base)
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError("alpha must be positive")
    text = normalize_script(text)
    if not text:
        return 0.0
    if math.isclose(alpha, 1.0):
        return shannon_entropy(text, base=base)
    counts = Counter(text)
    length = len(text)
    powered_sum = sum((count / length) ** alpha for count in counts.values())
    return math.log(powered_sum, base) / (1 - alpha)


def lempel_ziv_complexity(text: str) -> int:
    """Count distinct phrases in a greedy Lempel-Ziv 1976-style parsing."""
    text = normalize_script(text)
    if not text:
        return 0
    seen: set[str] = set()
    phrase = ""
    count = 0
    for character in text:
        phrase += character
        if phrase not in seen:
            seen.add(phrase)
            count += 1
            phrase = ""
    if phrase:
        count += 1
    return count


class EntropyCalculator:
    """Convenience interface for the supported entropy measures."""

    @staticmethod
    def shannon(text: str, *, base: float = 2) -> float:
        return shannon_entropy(text, base=base)

    @staticmethod
    def renyi(text: str, alpha: float, *, base: float = 2) -> float:
        return renyi_entropy(text, alpha, base=base)

    @staticmethod
    def lempel_ziv(text: str) -> int:
        return lempel_ziv_complexity(text)

    @classmethod
    def analyze(cls, text: str, *, renyi_alpha: float = 2) -> dict[str, float | int]:
        return {
            "shannon": cls.shannon(text),
            "renyi": cls.renyi(text, renyi_alpha),
            "renyi_alpha": renyi_alpha,
            "lempel_ziv_complexity": cls.lempel_ziv(text),
        }
