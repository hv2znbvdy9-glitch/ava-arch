"""Finite-order empirical Markov models for discrete symbol sequences."""

import random
from collections import Counter, defaultdict
from collections.abc import Hashable, Iterable, Sequence
from typing import Generic, TypeVar

Token = TypeVar("Token", bound=Hashable)
Context = tuple[Token, ...]


class MarkovChain(Generic[Token]):
    """A Markov chain fitted to a single sequence, with no smoothing."""

    def __init__(self, order: int = 1) -> None:
        if not isinstance(order, int) or isinstance(order, bool) or order not in (1, 2, 3):
            raise ValueError("order must be 1, 2 or 3")
        self.order = order
        self._counts: dict[Context, Counter[Token]] = {}

    def train(self, sequence: Iterable[Token]) -> "MarkovChain[Token]":
        """Replace the model with transition counts from the given sequence."""
        symbols = list(sequence)
        if len(symbols) <= self.order:
            raise ValueError("sequence must contain at least one transition")
        counts: dict[Context, Counter[Token]] = defaultdict(Counter)
        for i in range(self.order, len(symbols)):
            counts[tuple(symbols[i - self.order:i])][symbols[i]] += 1
        self._counts = dict(counts)
        return self

    def analyze_transitions(self) -> dict[Context, dict[Token, float]]:
        """Return independent copies of context-to-next-symbol probabilities."""
        return {
            context: {symbol: count / sum(counts.values()) for symbol, count in counts.items()}
            for context, counts in self._counts.items()
        }

    def transition_matrix(self) -> tuple[list[Context], list[Token], list[list[float]]]:
        """Return contexts, symbols and a row-stochastic matrix in insertion order."""
        transitions = self.analyze_transitions()
        contexts = list(transitions)
        symbols = list(dict.fromkeys(symbol for row in transitions.values() for symbol in row))
        return contexts, symbols, [[transitions[c].get(s, 0.0) for s in symbols] for c in contexts]

    def generate_sequences(
        self, length: int, n_sequences: int = 1, seed: int | None = None,
        start: Sequence[Token] | None = None,
    ) -> list[list[Token]]:
        """Generate sequences of at most length symbols, stopping at dead ends."""
        if not self._counts:
            raise ValueError("train the model before generation")
        if not isinstance(length, int) or isinstance(length, bool) or length < self.order:
            raise ValueError("length must be an integer at least as large as order")
        if not isinstance(n_sequences, int) or isinstance(n_sequences, bool) or n_sequences < 1:
            raise ValueError("n_sequences must be a positive integer")
        if start is not None and (len(start) != self.order or tuple(start) not in self._counts):
            raise ValueError("start must be an observed context of the model's order")
        rng = random.Random(seed)
        results = []
        for _ in range(n_sequences):
            sequence = list(start if start is not None else rng.choice(list(self._counts)))
            while len(sequence) < length:
                counts = self._counts.get(tuple(sequence[-self.order:]))
                if not counts:
                    break
                sequence.append(rng.choices(list(counts), weights=list(counts.values()))[0])
            results.append(sequence)
        return results
