"""Baseline character-transition and entropy analysis."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class Transition:
    """Observed transition and its probability given the source character."""

    source: str
    target: str
    count: int
    probability: float


@dataclass(frozen=True)
class AnalysisResult:
    """Summary statistics for a string treated as a sequence of code points."""

    character_count: int
    alphabet_size: int
    shannon_entropy_bits: float
    renyi_entropy_bits: float
    renyi_alpha: float
    transitions: tuple[Transition, ...]

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation."""
        return {
            "character_count": self.character_count,
            "alphabet_size": self.alphabet_size,
            "shannon_entropy_bits": self.shannon_entropy_bits,
            "renyi_entropy_bits": self.renyi_entropy_bits,
            "renyi_alpha": self.renyi_alpha,
            "transitions": [asdict(transition) for transition in self.transitions],
        }


def _entropy_bits(counts: Counter[str], alpha: float) -> float:
    total = sum(counts.values())
    if total == 0:
        return 0.0

    probabilities = (count / total for count in counts.values())
    if alpha == 1:
        return -sum(p * math.log2(p) for p in probabilities)
    return math.log2(sum(p**alpha for p in probabilities)) / (1 - alpha)


def analyze_text(text: str, *, renyi_alpha: float = 2.0) -> AnalysisResult:
    """Analyze character frequencies and first-order transitions in ``text``.

    Whitespace and all other Unicode code points are included as characters.
    Transition probabilities are conditional on the source character.
    """
    if not math.isfinite(renyi_alpha) or renyi_alpha <= 0:
        raise ValueError("renyi_alpha must be a finite positive number")

    character_counts = Counter(text)
    transition_counts: Counter[tuple[str, str]] = Counter(zip(text, text[1:]))
    source_counts = Counter(source for source, _ in transition_counts.elements())

    transitions = tuple(
        Transition(
            source=source,
            target=target,
            count=count,
            probability=count / source_counts[source],
        )
        for (source, target), count in sorted(transition_counts.items())
    )

    return AnalysisResult(
        character_count=len(text),
        alphabet_size=len(character_counts),
        shannon_entropy_bits=_entropy_bits(character_counts, 1),
        renyi_entropy_bits=_entropy_bits(character_counts, renyi_alpha),
        renyi_alpha=renyi_alpha,
        transitions=transitions,
    )
