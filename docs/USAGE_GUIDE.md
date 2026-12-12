# Anwendungsleitfaden

## Text und statistische Maße

```python
from ava_arch import (ScriptProcessor, MarkovChain, shannon_entropy,
                      renyi_entropy, conditional_entropy, lempel_ziv_complexity)

processor = ScriptProcessor("NFC")
text = processor.generate_synthetic(200, seed=7)
symbols = processor.extract_characters(text)
model = MarkovChain(order=2).train(symbols)
contexts, next_symbols, matrix = model.transition_matrix()
print(model.analyze_transitions(), model.generate_sequences(20, seed=7))
print(shannon_entropy(symbols), renyi_entropy(symbols, order=2))
print(conditional_entropy(symbols, order=2), lempel_ziv_complexity(symbols))
```

`processor.load("text.txt")` liest UTF-8. Die Extraktion liefert Unicode-Codepunkte,
keine Graphemcluster; Leerraum wird standardmäßig entfernt. NFC erhält
Unterschiede besser als die optionale Kompatibilitätsnormalisierung NFKC.
`processor.augment(symbols, deletion_rate=0.1, seed=7)` simuliert fehlende
Zeichen und sollte nicht unbesehen auf historische Daten angewandt werden.

## Neuronale Modelle

```python
import numpy as np
from ava_arch.neural_patterns import (build_cnn, build_lstm, extract_patterns,
                                      cluster_patterns, build_transfer_model)

# Beispieleingaben: echte Anwendungen benötigen sinnvolle Daten und Labels.
images = np.random.default_rng(7).random((8, 16, 16, 1)).astype("float32")
labels = np.arange(8) % 2
cnn = build_cnn((16, 16, 1), num_classes=2)
cnn.train_on_batch(images, labels)
features = extract_patterns(cnn, images)
clusters = cluster_patterns(features, n_clusters=2, seed=7)

lstm = build_lstm(vocab_size=4, sequence_length=3)
lstm.train_on_batch(np.array([[0, 1, 2], [1, 2, 3]]), np.array([3, 0]))

# Ein eigenes vertrauenswürdiges Keras-Featuremodell kann übergeben werden:
# classifier = build_transfer_model(base_model, num_classes=2, trainable=False)
```

CNN-Eingaben sind Arrays `(Stichproben, Höhe, Breite, Kanäle)` und Labels
Ganzzahlen. LSTM-Eingaben sind Arrays `(Stichproben, Sequenzlänge)` mit IDs von
0 bis `vocab_size - 1`; Labels sind die IDs der Folgesymbole. `extract_patterns`
gibt Aktivierungen der benannten `features`-Schicht zurück. Clusterlabels sind
beliebige Indizes. `build_transfer_model` lädt nichts herunter; nur
vertrauenswürdige Modelle und Gewichte verwenden.

## Grafiken

```python
from ava_arch.visualization import (plot_markov_graph, plot_entropy_heatmap,
                                     plot_pattern_frequencies, plot_distribution)
fig, ax = plot_markov_graph(model)
fig.savefig("markov.png")
fig2, ax2 = plot_entropy_heatmap([symbols], window=20)
fig3, ax3 = plot_pattern_frequencies(symbols, order=2)
fig4, ax4 = plot_distribution([0.1, 0.3, 0.5])
```

Alle Plot-Funktionen geben `(figure, axes)` zurück. Die Fenster-Heatmap zeigt
ungefüllte Felder für unterschiedlich lange Sequenzen. Nicht-ASCII-Codepunkte
erscheinen in Graphen und Häufigkeitsplots als `U+...`, damit die Beschriftung
auch ohne spezielle Schriftart eindeutig lesbar ist.
