# AVA-ARCH

Eine Python-Bibliothek zur **strukturellen** Analyse von Schriftzeichensequenzen:
Markov-Modelle, Entropie, LZ78, neuronale Merkmalsextraktion und Visualisierung.
Das Projekt entschlüsselt keine Schriften und trifft keine Aussagen über die
Bedeutung historischer Zeichen. Die mitgelieferten Daten sind synthetisch.

## Installation und Beispiel

Python 3.10–3.12 und eine TensorFlow-kompatible Plattform werden benötigt.
TensorFlow ist eine große Abhängigkeit; es wird erst für neuronale Funktionen importiert.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python examples/analyze_ancient_script.py --neural --output ./plots
python -m unittest discover -s tests -v
```

Das Beispiel trainiert ein kleines LSTM auf synthetischen Zufallsdaten und
speichert vier Grafiken. Trainingsergebnisse sind keine wissenschaftliche Evidenz.
Ohne `--neural` wird kein neuronales Modell trainiert; ohne `--output` werden
keine Dateien geschrieben. Für Server ohne Bildschirm `MPLBACKEND=Agg` setzen.

```python
from ava_arch import MarkovChain, shannon_entropy

sequence = "abacaba"
chain = MarkovChain(order=1).train(sequence)
print(chain.analyze_transitions())
print(shannon_entropy(sequence))  # Bits
```

Weitere Informationen: [Dokumentation](docs/README.md),
[mathematische Grundlagen](docs/MATHEMATICAL_FOUNDATIONS.md),
[Anwendungsleitfaden](docs/USAGE_GUIDE.md). Lizenz: [MIT](LICENSE).
