"""Small dependency-free metrics for comparing script transcriptions."""

from __future__ import annotations

import math
from collections import Counter

from ava_arch.core.script_processor import normalize_script


def levenshtein_distance(left: str, right: str) -> int:
    """Return the minimum number of insertions, deletions, and substitutions."""
    left, right = normalize_script(left), normalize_script(right)
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for row, left_char in enumerate(left, start=1):
        current = [row]
        for column, right_char in enumerate(right, start=1):
            current.append(min(
                current[-1] + 1,
                previous[column] + 1,
                previous[column - 1] + (left_char != right_char),
            ))
        previous = current
    return previous[-1]


def cosine_similarity(left: str, right: str) -> float:
    """Cosine similarity between character-frequency vectors."""
    left_counts, right_counts = Counter(normalize_script(left)), Counter(normalize_script(right))
    if not left_counts or not right_counts:
        return 1.0 if not left_counts and not right_counts else 0.0
    shared = left_counts.keys() & right_counts.keys()
    dot = sum(left_counts[key] * right_counts[key] for key in shared)
    left_norm = math.sqrt(sum(value * value for value in left_counts.values()))
    right_norm = math.sqrt(sum(value * value for value in right_counts.values()))
    return dot / (left_norm * right_norm)


def compare_texts(left: str, right: str) -> dict[str, float | int]:
    left, right = normalize_script(left), normalize_script(right)
    return {
        "levenshtein_distance": levenshtein_distance(left, right),
        "cosine_similarity": cosine_similarity(left, right),
        "length_difference": abs(len(left) - len(right)),
    }
