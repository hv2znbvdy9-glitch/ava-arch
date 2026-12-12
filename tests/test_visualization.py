import importlib.util
import unittest

from ava_arch import MarkovChain
from ava_arch.visualization import (
    plot_distribution, plot_entropy_heatmap, plot_markov_graph, plot_pattern_frequencies,
)


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "Matplotlib not installed")
class VisualizationTests(unittest.TestCase):
    def test_plots(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plots = [
            plot_markov_graph(MarkovChain(2).train("abcabc")),
            plot_entropy_heatmap(["abcabc", "ab"], window=3),
            plot_pattern_frequencies("ababc", order=2),
            plot_distribution([0, 1, 1, 2]),
        ]
        for figure, _ in plots:
            figure.canvas.draw()
            plt.close(figure)
        with self.assertRaises(ValueError):
            plot_entropy_heatmap(["ab"], window=3)

    def test_non_ascii_labels_are_readable_without_script_fonts(self):
        import matplotlib.pyplot as plt

        figure, ax = plot_pattern_frequencies("𐀀𐀁")
        self.assertEqual([label.get_text() for label in ax.get_xticklabels()], ["U+10000", "U+10001"])
        plt.close(figure)


if __name__ == "__main__":
    unittest.main()
