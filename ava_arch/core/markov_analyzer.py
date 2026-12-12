"""Character-level Markov transition analysis."""

from __future__ import annotations

from collections import Counter, defaultdict

from ava_arch.core.script_processor import normalize_script


class MarkovChain:
    """Build a first-order character transition model from a text sequence."""

    def __init__(self, text: str = "") -> None:
        self.text = normalize_script(text)
        self.transition_counts: dict[str, Counter[str]] = defaultdict(Counter)
        for current, following in zip(self.text, self.text[1:]):
            self.transition_counts[current][following] += 1

    @property
    def states(self) -> tuple[str, ...]:
        """All observed characters in stable sorted order."""
        return tuple(sorted(set(self.text)))

    def transition_matrix(self, *, probabilities: bool = True) -> dict[str, dict[str, float | int]]:
        """Return a sparse row mapping of transition counts or probabilities."""
        result: dict[str, dict[str, float | int]] = {}
        for source in self.states:
            row = self.transition_counts[source]
            total = sum(row.values())
            if probabilities:
                result[source] = {
                    target: count / total for target, count in sorted(row.items())
                } if total else {}
            else:
                result[source] = dict(sorted(row.items()))
        return result

    def analyze(self) -> dict[str, object]:
        """Return a JSON-serializable summary of the chain."""
        return {
            "states": list(self.states),
            "transition_matrix": self.transition_matrix(),
            "transition_counts": self.transition_matrix(probabilities=False),
            "transition_total": max(0, len(self.text) - 1),
        }
