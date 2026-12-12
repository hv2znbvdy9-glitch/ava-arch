import unittest

from ava_arch.core.comparison_engine import compare_texts, levenshtein_distance
from ava_arch.core.entropy_calculator import (
    EntropyCalculator,
    lempel_ziv_complexity,
    renyi_entropy,
    shannon_entropy,
)
from ava_arch.core.markov_analyzer import MarkovChain
from ava_arch.core.neural_patterns import find_repeated_patterns
from ava_arch.core.script_processor import generate_synthetic_text, normalize_script
from ava_arch.core.visualization import transition_graph


class ScriptProcessorTests(unittest.TestCase):
    def test_normalization_composes_unicode_without_changing_whitespace(self):
        self.assertEqual(normalize_script("e\u0301 \n"), "é \n")

    def test_synthetic_text_is_repeatable_and_checks_arguments(self):
        self.assertEqual(
            generate_synthetic_text("ab", 20, seed=4),
            generate_synthetic_text("ab", 20, seed=4),
        )
        with self.assertRaises(ValueError):
            generate_synthetic_text("", 1)


class MarkovTests(unittest.TestCase):
    def test_transition_counts_and_probabilities(self):
        chain = MarkovChain("ababa")
        self.assertEqual(chain.transition_matrix(probabilities=False), {
            "a": {"b": 2},
            "b": {"a": 2},
        })
        self.assertEqual(chain.transition_matrix(), {
            "a": {"b": 1.0},
            "b": {"a": 1.0},
        })
        self.assertEqual(chain.analyze()["transition_total"], 4)

    def test_empty_and_terminal_state(self):
        self.assertEqual(MarkovChain("").analyze()["states"], [])
        self.assertEqual(MarkovChain("x").transition_matrix(), {"x": {}})

    def test_graph_uses_counted_edges(self):
        self.assertEqual(transition_graph("aba")["edges"], [
            {"source": "a", "target": "b", "weight": 1},
            {"source": "b", "target": "a", "weight": 1},
        ])


class EntropyTests(unittest.TestCase):
    def test_known_entropy_values_and_empty_text(self):
        self.assertAlmostEqual(shannon_entropy("aabb"), 1.0)
        self.assertAlmostEqual(renyi_entropy("aabb", 2), 1.0)
        self.assertEqual(shannon_entropy(""), 0.0)
        self.assertEqual(lempel_ziv_complexity(""), 0)
        self.assertEqual(EntropyCalculator.analyze(""), {
            "shannon": 0.0,
            "renyi": 0.0,
            "renyi_alpha": 2,
            "lempel_ziv_complexity": 0,
        })

    def test_renyi_alpha_one_equals_shannon_and_validation(self):
        self.assertAlmostEqual(renyi_entropy("ababa", 1), shannon_entropy("ababa"))
        with self.assertRaises(ValueError):
            renyi_entropy("abc", float("inf"))
        with self.assertRaises(ValueError):
            shannon_entropy("abc", base=1)

    def test_entropy_is_consistent_after_unicode_normalization(self):
        self.assertAlmostEqual(shannon_entropy("e\u0301é"), 0.0)


class PatternAndComparisonTests(unittest.TestCase):
    def test_repeated_patterns_are_ranked_by_count(self):
        patterns = find_repeated_patterns("abab", min_size=2, max_size=2)
        self.assertEqual(patterns[0], {"pattern": "ab", "count": 2})
        with self.assertRaises(ValueError):
            find_repeated_patterns("text", min_size=0)

    def test_text_comparison_edge_cases(self):
        self.assertEqual(levenshtein_distance("kitten", "sitting"), 3)
        self.assertEqual(compare_texts("", "")["cosine_similarity"], 1.0)
        self.assertEqual(compare_texts("", "a")["cosine_similarity"], 0.0)


if __name__ == "__main__":
    unittest.main()
