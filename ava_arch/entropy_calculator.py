"""Empirical information measures for sequences of discrete symbols."""

import math
from collections import Counter
from collections.abc import Hashable, Iterable, Sequence
from typing import TypeVar

from .utils import probabilities, validate_base

Token = TypeVar("Token", bound=Hashable)


def shannon_entropy(sequence: Iterable[Token], base: float = 2) -> float:
    """Return empirical Shannon entropy (bits by default); empty input is zero."""
    validate_base(base)
    return -sum(p * math.log(p, base) for p in probabilities(sequence))


def renyi_entropy(sequence: Iterable[Token], order: float = 2, base: float = 2) -> float:
    """Return empirical Rényi entropy for order >= 0, including infinity."""
    validate_base(base)
    if math.isnan(order) or order < 0:
        raise ValueError("order must be non-negative")
    ps = probabilities(sequence)
    if not ps:
        return 0.0
    if order == 1:
        return -sum(p * math.log(p, base) for p in ps)
    if math.isinf(order):
        return -math.log(max(ps), base)
    if order == 0:
        return math.log(len(ps), base)
    # Log-sum-exp avoids underflow for large orders.
    logs = [order * math.log(p) for p in ps]
    largest = max(logs)
    return (largest + math.log(sum(math.exp(value - largest) for value in logs))) / (
        (1 - order) * math.log(base)
    )


def conditional_entropy(sequence: Sequence[Token], order: int = 1, base: float = 2) -> float:
    """Estimate H(X_t | X_(t-order)..X_(t-1)) from observed windows."""
    validate_base(base)
    if not isinstance(order, int) or isinstance(order, bool) or order < 1:
        raise ValueError("order must be a positive integer")
    windows = [tuple(sequence[i - order:i + 1]) for i in range(order, len(sequence))]
    if not windows:
        return 0.0
    contexts = Counter(window[:-1] for window in windows)
    joint = Counter(windows)
    total = len(windows)
    return -sum((count / total) * math.log(count / contexts[window[:-1]], base)
                for window, count in joint.items())


def lempel_ziv_complexity(sequence: Sequence[Token]) -> int:
    """Count phrases in the LZ78 incremental parsing, including a final known suffix.

    This is a raw phrase count, not normalized LZ76 complexity or compressed size.
    """
    phrases: set[tuple[Token, ...]] = set()
    current: tuple[Token, ...] = ()
    count = 0
    for symbol in sequence:
        current += (symbol,)
        if current not in phrases:
            phrases.add(current)
            count += 1
            current = ()
    return count + bool(current)
