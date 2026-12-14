import math
import unittest

from ava_arch.analysis import (
    analyze, generate_script, lempel_ziv_complexity, markov_transitions,
    renyi_entropy, shannon_entropy,
)


class AnalysisTests(unittest.TestCase):
    def test_entropy_and_transitions(self):
        result = analyze("abab", window_size=2)
        self.assertAlmostEqual(result["shannon_entropy"], 1)
        self.assertAlmostEqual(result["renyi_entropy"], 1)
        self.assertEqual(result["transitions"], {"a": {"b": 1.0}, "b": {"a": 1.0}})
        self.assertEqual(result["entropy_windows"], [
            {"start": 0, "end": 2, "entropy": 1.0},
            {"start": 2, "end": 4, "entropy": 1.0},
        ])

    def test_renyi_limits_and_lz78(self):
        self.assertAlmostEqual(renyi_entropy("aaab", 1), shannon_entropy("aaab"))
        self.assertAlmostEqual(renyi_entropy("aaab", 1e308), -math.log2(0.75))
        self.assertEqual(lempel_ziv_complexity("aaaa"), 3)
        self.assertEqual(markov_transitions("a"), {})

    def test_validation(self):
        for text in ("", "a" * 10001):
            with self.assertRaises(ValueError):
                analyze(text)
        for alpha in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                renyi_entropy("abc", alpha)
        with self.assertRaises(ValueError):
            analyze("a", window_size=0)

    def test_synthetic_generation(self):
        self.assertEqual(generate_script("abc", 100, 7), generate_script("abc", 100, 7))
        self.assertEqual(len(generate_script("abc", 100, 7)), 100)
        with self.assertRaises(ValueError):
            generate_script("aab", 10)


if __name__ == "__main__":
    unittest.main()
