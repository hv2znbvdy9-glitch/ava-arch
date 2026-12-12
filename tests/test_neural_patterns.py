import importlib.util
import unittest

from ava_arch.neural_patterns import (
    build_cnn, build_lstm, build_transfer_model, cluster_patterns, extract_patterns,
)


@unittest.skipUnless(importlib.util.find_spec("tensorflow"), "TensorFlow not installed")
class NeuralTests(unittest.TestCase):
    def test_cnn_lstm_and_transfer(self):
        import numpy as np
        import tensorflow as tf

        tf.keras.utils.set_random_seed(5)
        images = np.zeros((4, 8, 8, 1), dtype="float32")
        cnn = build_cnn((8, 8, 1), 2)
        cnn.train_on_batch(images, np.array([0, 1, 0, 1]))
        features = extract_patterns(cnn, images)
        self.assertEqual(features.shape, (4, 32))
        lstm = build_lstm(4, 3)
        lstm.train_on_batch(np.array([[0, 1, 2], [1, 2, 3]]), np.array([3, 0]))
        self.assertEqual(extract_patterns(lstm, np.array([[0, 1, 2]])).shape, (1, 32))
        base = tf.keras.Model(cnn.inputs, cnn.get_layer("features").output)
        transfer = build_transfer_model(base, 3)
        self.assertFalse(base.trainable)
        self.assertEqual(tuple(transfer(images).shape), (4, 3))


@unittest.skipUnless(importlib.util.find_spec("scipy"), "SciPy not installed")
class ClusterTests(unittest.TestCase):
    def test_clustering(self):
        features = [[0, 0], [0, 0.1], [10, 10], [10, 10.1]]
        labels = cluster_patterns(features, 2, seed=3)
        self.assertEqual(labels[0], labels[1])
        self.assertNotEqual(labels[0], labels[2])
        with self.assertRaises(ValueError):
            cluster_patterns([[1, 1], [1, 1]], 2)


if __name__ == "__main__":
    unittest.main()
