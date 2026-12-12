"""Opt-in neural feature extraction; outputs are not decipherments.

TensorFlow models require explicitly supplied training data and labels. No pretrained
weights are downloaded or loaded by this module.
"""

from typing import Any


def build_cnn(input_shape: tuple[int, int, int], num_classes: int) -> Any:
    """Build an untrained image classifier for fixed-size glyph images."""
    import tensorflow as tf

    if len(input_shape) != 3 or min(input_shape) < 1 or num_classes < 2:
        raise ValueError("input_shape must be (height, width, channels); num_classes >= 2")
    inputs = tf.keras.Input(shape=input_shape)
    x = tf.keras.layers.Conv2D(16, 3, padding="same", activation="relu")(inputs)
    x = tf.keras.layers.MaxPooling2D(pool_size=2, padding="same")(x)
    x = tf.keras.layers.Conv2D(32, 3, padding="same", activation="relu")(x)
    x = tf.keras.layers.GlobalAveragePooling2D(name="features")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def build_lstm(vocab_size: int, sequence_length: int, embedding_dim: int = 16) -> Any:
    """Build an untrained next-symbol classifier for integer-encoded sequences.

    Symbol IDs must be in [0, vocab_size); output classes have the same IDs.
    """
    import tensorflow as tf

    if vocab_size < 2 or sequence_length < 1 or embedding_dim < 1:
        raise ValueError("vocab_size must be >= 2 and dimensions must be positive")
    inputs = tf.keras.Input(shape=(sequence_length,), dtype="int32")
    x = tf.keras.layers.Embedding(vocab_size, embedding_dim)(inputs)
    x = tf.keras.layers.LSTM(32, name="features")(x)
    outputs = tf.keras.layers.Dense(vocab_size, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def build_transfer_model(base_model: Any, num_classes: int, trainable: bool = False) -> Any:
    """Attach a classifier to a caller-supplied Keras feature model.

    The caller is responsible for trusted weights and compatible preprocessing.
    """
    import tensorflow as tf

    if num_classes < 2:
        raise ValueError("num_classes must be at least 2")
    base_model.trainable = trainable
    inputs = tf.keras.Input(shape=base_model.input_shape[1:])
    x = base_model(inputs, training=False)
    if len(x.shape) == 4:
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
    elif len(x.shape) == 3:
        x = tf.keras.layers.GlobalAveragePooling1D()(x)
    elif len(x.shape) != 2:
        x = tf.keras.layers.Flatten()(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def extract_patterns(model: Any, samples: Any, layer: str = "features") -> Any:
    """Return activations from a named feature layer, without training the model."""
    import tensorflow as tf

    extractor = tf.keras.Model(model.input, model.get_layer(layer).output)
    return extractor(samples, training=False).numpy()


def cluster_patterns(features: Any, n_clusters: int = 2, seed: int = 0) -> Any:
    """Cluster feature vectors using SciPy k-means; labels are arbitrary indices."""
    import numpy as np
    from scipy.cluster.vq import kmeans2

    data = np.asarray(features, dtype=float)
    if data.ndim != 2 or not np.isfinite(data).all():
        raise ValueError("features must be a finite two-dimensional array")
    if (not isinstance(n_clusters, int) or isinstance(n_clusters, bool)
            or n_clusters < 1 or n_clusters > len(data)):
        raise ValueError("n_clusters must be between 1 and the number of samples")
    if len(np.unique(data, axis=0)) < n_clusters:
        raise ValueError("n_clusters exceeds the number of distinct feature vectors")
    _, labels = kmeans2(data, n_clusters, minit="++", seed=seed, missing="raise")
    return labels
