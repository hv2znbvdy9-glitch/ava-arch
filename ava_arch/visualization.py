"""Plot empirical structural summaries; functions return matplotlib figure/axes."""

from collections import Counter
from collections.abc import Hashable, Sequence
from typing import Any

from .entropy_calculator import shannon_entropy
from .markov_analyzer import MarkovChain


def _label(token: Hashable) -> str:
    """Keep non-ASCII code points identifiable even without a matching font."""
    if isinstance(token, str) and len(token) == 1 and ord(token) > 127:
        return f"U+{ord(token):04X}"
    return str(token)


def plot_markov_graph(chain: MarkovChain, seed: int = 0) -> tuple[Any, Any]:
    """Draw a directed context graph with edges labeled by transition probability."""
    import matplotlib.pyplot as plt
    import networkx as nx

    transitions = chain.analyze_transitions()
    if not transitions:
        raise ValueError("train the model before plotting")
    graph = nx.DiGraph()
    for context, row in transitions.items():
        for symbol, probability in row.items():
            target = (*context[1:], symbol)
            graph.add_edge(context, target, weight=probability)
    fig, ax = plt.subplots()
    positions = nx.spring_layout(graph, seed=seed)
    nx.draw_networkx(graph, positions, ax=ax, labels={node: " ".join(map(_label, node)) for node in graph})
    nx.draw_networkx_edge_labels(
        graph, positions, ax=ax,
        edge_labels={(a, b): f"{data['weight']:.2f}" for a, b, data in graph.edges(data=True)},
    )
    ax.set_title(f"Order-{chain.order} transitions")
    ax.axis("off")
    return fig, ax


def plot_entropy_heatmap(sequences: Sequence[Sequence[Hashable]], window: int = 10) -> tuple[Any, Any]:
    """Plot sliding-window Shannon entropy for each sequence; missing cells are blank."""
    import matplotlib.pyplot as plt
    import numpy as np

    if not isinstance(window, int) or isinstance(window, bool) or window < 1:
        raise ValueError("window must be a positive integer")
    rows = [[shannon_entropy(sequence[i:i + window])
             for i in range(len(sequence) - window + 1)] for sequence in sequences]
    width = max((len(row) for row in rows), default=0)
    if not width:
        raise ValueError("at least one sequence must be as long as window")
    values = np.full((len(rows), width), np.nan)
    for index, row in enumerate(rows):
        values[index, :len(row)] = row
    fig, ax = plt.subplots()
    image = ax.imshow(values, aspect="auto", interpolation="nearest")
    fig.colorbar(image, ax=ax, label="Shannon entropy (bits)")
    ax.set(xlabel="Window start", ylabel="Sequence", title="Sliding-window entropy")
    return fig, ax


def plot_pattern_frequencies(sequence: Sequence[Hashable], order: int = 1) -> tuple[Any, Any]:
    """Plot counts of overlapping n-grams."""
    import matplotlib.pyplot as plt

    if not isinstance(order, int) or isinstance(order, bool) or order < 1:
        raise ValueError("order must be a positive integer")
    counts = Counter(tuple(sequence[i:i + order]) for i in range(len(sequence) - order + 1))
    fig, ax = plt.subplots()
    ax.bar(range(len(counts)), list(counts.values()))
    ax.set_xticks(range(len(counts)), [" ".join(map(_label, pattern)) for pattern in counts], rotation=45)
    ax.set(xlabel="Pattern", ylabel="Count", title=f"Order-{order} pattern frequencies")
    fig.tight_layout()
    return fig, ax


def plot_distribution(values: Sequence[float], bins: int = 10) -> tuple[Any, Any]:
    """Plot a histogram of numerical observations."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    ax.hist(values, bins=bins)
    ax.set(xlabel="Value", ylabel="Count", title="Observed distribution")
    return fig, ax
