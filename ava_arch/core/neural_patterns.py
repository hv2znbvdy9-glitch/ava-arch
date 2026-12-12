"""Deterministic repeated n-gram discovery (a baseline, not a neural model)."""

from __future__ import annotations

from collections import Counter

from ava_arch.core.script_processor import normalize_script


def find_repeated_patterns(text: str, *, min_size: int = 2, max_size: int = 5) -> list[dict[str, object]]:
    """Return repeated character n-grams, sorted by frequency then pattern."""
    if min_size < 1 or max_size < min_size:
        raise ValueError("require 1 <= min_size <= max_size")
    text = normalize_script(text)
    patterns: Counter[str] = Counter()
    for size in range(min_size, max_size + 1):
        patterns.update(text[index : index + size] for index in range(len(text) - size + 1))
    return [
        {"pattern": pattern, "count": count}
        for pattern, count in sorted(
            ((pattern, count) for pattern, count in patterns.items() if count > 1),
            key=lambda item: (-item[1], item[0]),
        )
    ]
