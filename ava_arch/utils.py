"""Shared validation helpers."""

import math
from collections import Counter
from collections.abc import Hashable, Iterable
from typing import TypeVar

Token = TypeVar("Token", bound=Hashable)


def probabilities(sequence: Iterable[Token]) -> list[float]:
    """Return empirical probabilities; an empty sample has no probabilities."""
    counts = Counter(sequence)
    total = sum(counts.values())
    return [count / total for count in counts.values()] if total else []


def validate_base(base: float) -> None:
    """Validate a logarithm base greater than one."""
    if not math.isfinite(base) or base <= 1:
        raise ValueError("base must be finite and greater than 1")
