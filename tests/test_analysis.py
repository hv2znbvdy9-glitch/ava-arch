import math
import unittest

from ava_arch import analyze_text


class AnalyzeTextTests(unittest.TestCase):
    def test_entropy_and_conditional_transition_probabilities(self):
        result = analyze_text("abac")

        self.assertEqual(result.character_count, 4)
        self.assertEqual(result.alphabet_size, 3)
        self.assertAlmostEqual(result.shannon_entropy_bits, 1.5)
        self.assertAlmostEqual(result.renyi_entropy_bits, -math.log2(3 / 8))
        self.assertEqual(
            [(item.source, item.target, item.count, item.probability) for item in result.transitions],
            [("a", "b", 1, 0.5), ("a", "c", 1, 0.5), ("b", "a", 1, 1.0)],
        )

    def test_empty_and_single_character_inputs_have_no_transitions(self):
        empty = analyze_text("")
        single = analyze_text("𒀀")

        self.assertEqual(empty.character_count, 0)
        self.assertEqual(empty.alphabet_size, 0)
        self.assertEqual(empty.shannon_entropy_bits, 0)
        self.assertEqual(empty.transitions, ())
        self.assertEqual(single.alphabet_size, 1)
        self.assertEqual(single.transitions, ())

    def test_whitespace_is_counted_as_a_character(self):
        result = analyze_text("a a")

        self.assertEqual(result.character_count, 3)
        self.assertEqual(result.alphabet_size, 2)
        self.assertEqual([(t.source, t.target) for t in result.transitions], [(" ", "a"), ("a", " ")])

    def test_renyi_alpha_must_be_finite_and_positive(self):
        for alpha in (0, -1, float("inf"), float("nan")):
            with self.subTest(alpha=alpha), self.assertRaises(ValueError):
                analyze_text("text", renyi_alpha=alpha)

    def test_alpha_one_matches_shannon_entropy(self):
        result = analyze_text("abac", renyi_alpha=1)

        self.assertEqual(result.shannon_entropy_bits, result.renyi_entropy_bits)


if __name__ == "__main__":
    unittest.main()
