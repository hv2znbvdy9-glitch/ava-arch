# Mathematische Grundlagen

Für beobachtete Symbolhäufigkeiten `n(x)` und Gesamtzahl `N` wird
`p(x) = n(x)/N` verwendet. Logarithmen haben standardmäßig Basis 2; die Einheit
ist dann Bit. Leere Eingaben ergeben für die Entropien 0.

## Markov-Ketten

Für Ordnung `k` wird `P(x_t | x_(t-k), ..., x_(t-1))` durch die relative
Häufigkeit des nächsten Symbols für jeden beobachteten Kontext geschätzt. Jede
Zeile der Übergangsmatrix summiert sich auf 1. Es gibt keine Glättung. Eine
Generierung beginnt mit einem beobachteten Kontext und stoppt, wenn ein Kontext
keinen beobachteten Nachfolger hat; die Ausgabe kann daher kürzer als angefordert
sein. Ein einzelner `train`-Aufruf ersetzt das vorherige Modell. Verschiedene
Texte dürfen nicht ohne Berücksichtigung ihrer Grenzen zusammengefügt werden.

## Entropie und Komplexität

- Shannon: `H(X) = -sum_x p(x) log_2 p(x)`, wobei Nullterme entfallen.
- Rényi: `H_alpha(X) = log_2(sum_x p(x)^alpha)/(1-alpha)` für
  `alpha >= 0, alpha != 1`; bei 1 gilt Shannon, bei 0 `log_2` der Anzahl
  beobachteter Symbole und bei unendlich `-log_2(max p(x))`.
- Bedingte Entropie: `H(X_t | C_t) = -sum_(c,x) p(c,x) log_2 p(x|c)`.
  Hier werden ausschließlich vollständige überlappende Fenster der Länge
  `order + 1` gezählt. Ohne vollständiges Fenster ist das Ergebnis 0.
- Lempel–Ziv: Die Implementierung zählt die Phrasen einer inkrementellen
  **LZ78**-Zerlegung. Ein verbleibendes bereits bekanntes Suffix zählt als
  letzte Phrase. Der rohe Wert ist weder normalisiert noch LZ76 oder die
  tatsächliche komprimierte Dateigröße.

Diese Plug-in-Schätzer sind bei kleinen Stichproben verzerrt; keine
Unsicherheitsintervalle oder Korrekturen werden implizit berechnet.

## Neuronale Modelle

Das CNN klassifiziert vorbereitete Bilder, das LSTM sagt das nächste
integerkodierte Symbol voraus. Feature-Layer und k-means liefern numerische
Strukturen, keine Bedeutungen. Gewichte sind initial untrainiert; die
Verantwortung für Trainingsdaten, unabhängige Testdaten, Hyperparameter,
Reproduzierbarkeit und die Interpretation liegt bei den Anwendern. Ergebnisse
können je nach TensorFlow-Version und Hardware variieren.
