import math
import unittest

from ava_arch import conditional_entropy, lempel_ziv_complexity, renyi_entropy, shannon_entropy


class EntropyTests(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(shannon_entropy(""), 0)
        self.assertEqual(shannon_entropy("aaaa"), 0)
        self.assertAlmostEqual(shannon_entropy("aabb"), 1)
        for order in (0, 1, 2, math.inf):
            self.assertAlmostEqual(renyi_entropy("aabb", order), 1)
        self.assertAlmostEqual(renyi_entropy("aaab", 2), -math.log2(0.625))
        self.assertAlmostEqual(conditional_entropy("ababab"), 0)
        self.assertAlmostEqual(conditional_entropy("aaba"), 2 / 3)

    def test_lz78_phrase_count(self):
        self.assertEqual(lempel_ziv_complexity(""), 0)
        self.assertEqual(lempel_ziv_complexity("aaaa"), 3)
        self.assertEqual(lempel_ziv_complexity("abab"), 3)

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            shannon_entropy("a", base=1)
        with self.assertRaises(ValueError):
            renyi_entropy("a", order=-1)
        with self.assertRaises(ValueError):
            conditional_entropy("abc", order=0)


if __name__ == "__main__":
    unittest.main()
