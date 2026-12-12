import unittest

from ava_arch import MarkovChain


class MarkovTests(unittest.TestCase):
    def test_probabilities_and_matrix(self):
        chain = MarkovChain().train("abaca")
        self.assertEqual(chain.analyze_transitions()[("a",)], {"b": 0.5, "c": 0.5})
        contexts, symbols, matrix = chain.transition_matrix()
        self.assertEqual(len(contexts), len(matrix))
        self.assertTrue(all(abs(sum(row) - 1) < 1e-12 for row in matrix))
        self.assertEqual(set(symbols), {"a", "b", "c"})

    def test_higher_orders_and_reproducibility(self):
        for order in (1, 2, 3):
            chain = MarkovChain(order).train("abcabcabc")
            self.assertEqual(chain.generate_sequences(20, seed=7),
                             chain.generate_sequences(20, seed=7))
            self.assertEqual(len(chain.generate_sequences(20, seed=7)[0]), 20)

    def test_dead_end_and_invalid_input(self):
        chain = MarkovChain().train("ab")
        self.assertEqual(chain.generate_sequences(10, start="a"), [["a", "b"]])
        for order in (0, 4, True):
            with self.assertRaises(ValueError):
                MarkovChain(order)
        with self.assertRaises(ValueError):
            chain.train("a")
        with self.assertRaises(ValueError):
            chain.generate_sequences(10, start="b")


if __name__ == "__main__":
    unittest.main()
