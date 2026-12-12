"""Dependency-free data structures for rendering analysis results elsewhere."""

from __future__ import annotations

from ava_arch.core.markov_analyzer import MarkovChain


def transition_graph(text: str) -> dict[str, object]:
    """Represent observed Markov transitions as nodes and weighted edges."""
    chain = MarkovChain(text)
    matrix = chain.transition_matrix(probabilities=False)
    edges = [
        {"source": source, "target": target, "weight": weight}
        for source, row in matrix.items()
        for target, weight in row.items()
    ]
    return {"nodes": list(chain.states), "edges": edges}
