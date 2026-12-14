"""Character-level statistics for exploratory corpus analysis."""

from collections import Counter, defaultdict
from math import isfinite, log2
from random import Random


MAX_TEXT_LENGTH = 10000


def _validate_text(text: str) -> None:
    if not text or len(text) > MAX_TEXT_LENGTH:
        raise ValueError(f"text must contain 1 to {MAX_TEXT_LENGTH} characters")


def shannon_entropy(text: str) -> float:
    _validate_text(text)
    return -sum((count / len(text)) * log2(count / len(text))
                for count in Counter(text).values())


def renyi_entropy(text: str, alpha: float = 2.0) -> float:
    _validate_text(text)
    if not isfinite(alpha) or alpha <= 0:
        raise ValueError("alpha must be finite and greater than zero")
    if abs(alpha - 1.0) < 1e-8:
        return shannon_entropy(text)
    counts = Counter(text).values()
    largest = max(counts)
    scaled_sum = sum(2 ** (alpha * log2(count / largest)) for count in counts)
    return (alpha / (1 - alpha) * log2(largest / len(text))
            + log2(scaled_sum) / (1 - alpha))


def lempel_ziv_complexity(text: str) -> int:
    """Count distinct LZ78 phrases, including a final incomplete phrase."""
    _validate_text(text)
    phrases: set[str] = set()
    current = ""
    count = 0
    for symbol in text:
        current += symbol
        if current not in phrases:
            phrases.add(current)
            count += 1
            current = ""
    return count + bool(current)


def markov_transitions(text: str) -> dict[str, dict[str, float]]:
    _validate_text(text)
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for left, right in zip(text, text[1:]):
        counts[left][right] += 1
    return {left: {right: count / total
                   for right, count in sorted(row.items())}
            for left, row in sorted(counts.items()) for total in [sum(row.values())]}


def entropy_windows(text: str, window_size: int = 32) -> list[dict[str, float | int]]:
    _validate_text(text)
    if window_size < 1 or window_size > MAX_TEXT_LENGTH:
        raise ValueError(f"window_size must be between 1 and {MAX_TEXT_LENGTH}")
    return [{"start": start, "end": min(start + window_size, len(text)),
             "entropy": shannon_entropy(text[start:start + window_size])}
            for start in range(0, len(text), window_size)]


def analyze(text: str, alpha: float = 2.0, window_size: int = 32) -> dict:
    return {
        "length": len(text),
        "frequencies": dict(sorted(Counter(text).items())),
        "shannon_entropy": shannon_entropy(text),
        "renyi_entropy": renyi_entropy(text, alpha),
        "renyi_alpha": alpha,
        "lz78_phrases": lempel_ziv_complexity(text),
        "transitions": markov_transitions(text),
        "entropy_windows": entropy_windows(text, window_size),
    }


def generate_script(alphabet: str, length: int, seed: int | None = None) -> str:
    if not alphabet or len(set(alphabet)) != len(alphabet):
        raise ValueError("alphabet must contain unique characters")
    if not 1 <= length <= MAX_TEXT_LENGTH:
        raise ValueError(f"length must be between 1 and {MAX_TEXT_LENGTH}")
    rng = Random(seed)
    return "".join(rng.choice(alphabet) for _ in range(length))
