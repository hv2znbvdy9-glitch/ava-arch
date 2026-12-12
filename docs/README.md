# Dokumentation

AVA-ARCH untersucht diskrete Symbole und Bilder auf statistische Strukturen;
keine Funktion weist Zeichen eine Bedeutung zu. Siehe
[mathematische Grundlagen](MATHEMATICAL_FOUNDATIONS.md) und
[Anwendungsleitfaden](USAGE_GUIDE.md).

## Module

- `markov_analyzer`: empirische Markov-Modelle der Ordnung 1–3.
- `entropy_calculator`: Shannon-, Rényi-, bedingte Entropie und LZ78.
- `script_processor`: Unicode-Normalisierung, Extraktion, synthetische Daten und Löschung.
- `neural_patterns`: untrainierte CNN-/LSTM-Modelle, Merkmale, Cluster und Transfer Learning.
- `visualization`: Markov-Graphen, Entropie-Heatmaps, Häufigkeiten und Histogramme.
- `utils`: interne Wahrscheinlichkeits- und Parameterprüfung.

Alle Maße hängen von Eingabe, Tokenisierung, Stichprobengröße und Modellannahmen
ab. Dokumentiere Datenquelle, Vorverarbeitung, Samenwerte und Auswertung.
Historische Korpora sind oft klein, unvollständig und nicht unabhängig. Ergebnisse
sollten gegen geeignete Baselines und auf getrennten Daten überprüft werden.
