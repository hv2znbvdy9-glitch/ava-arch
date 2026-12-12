"""Run: python examples/analyze_ancient_script.py --neural --output ./plots"""

import argparse
from pathlib import Path

from ava_arch import (
    MarkovChain, ScriptProcessor, conditional_entropy, lempel_ziv_complexity,
    renyi_entropy, shannon_entropy,
)
from ava_arch.visualization import (
    plot_distribution, plot_entropy_heatmap, plot_markov_graph, plot_pattern_frequencies,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze synthetic symbols, not historical text.")
    parser.add_argument("--neural", action="store_true", help="train a tiny LSTM demonstration")
    parser.add_argument("--output", type=Path, help="directory for generated plots")
    args = parser.parse_args()

    text = ScriptProcessor.generate_synthetic(200, seed=42)
    symbols = ScriptProcessor().extract_characters(text)
    chain = MarkovChain(order=1).train(symbols)
    print("Synthetic symbols:", len(symbols))
    print("Shannon entropy (bits):", round(shannon_entropy(symbols), 4))
    print("Rényi entropy, order 2:", round(renyi_entropy(symbols, 2), 4))
    print("Conditional entropy:", round(conditional_entropy(symbols), 4))
    print("LZ78 phrases:", lempel_ziv_complexity(symbols))
    print("Transitions:", chain.analyze_transitions())
    print("Generated sample:", "".join(chain.generate_sequences(20, seed=42)[0]))

    if args.neural:
        import numpy as np
        import tensorflow as tf

        from ava_arch.neural_patterns import build_lstm, cluster_patterns, extract_patterns

        tf.keras.utils.set_random_seed(42)
        alphabet = sorted(set(symbols))
        ids = np.array([alphabet.index(symbol) for symbol in symbols], dtype="int32")
        x = np.array([ids[i:i + 3] for i in range(len(ids) - 3)])
        y = ids[3:]
        model = build_lstm(len(alphabet), sequence_length=3)
        loss, accuracy = model.train_on_batch(x, y)
        features = extract_patterns(model, x[:20])
        clusters = cluster_patterns(features, n_clusters=2, seed=42)
        print(f"LSTM training-batch loss: {loss:.4f}; accuracy: {accuracy:.4f}")
        print("Feature cluster assignments:", clusters.tolist())

    if args.output:
        import matplotlib.pyplot as plt

        args.output.mkdir(parents=True, exist_ok=True)
        first_row = next(iter(chain.analyze_transitions().values()))
        plots = {
            "markov.png": plot_markov_graph(chain),
            "entropy.png": plot_entropy_heatmap([symbols], window=20),
            "patterns.png": plot_pattern_frequencies(symbols),
            "distribution.png": plot_distribution(list(first_row.values()), bins=5),
        }
        for name, (figure, _) in plots.items():
            figure.savefig(args.output / name, bbox_inches="tight")
            plt.close(figure)
        print("Plots written to:", args.output)


if __name__ == "__main__":
    main()
