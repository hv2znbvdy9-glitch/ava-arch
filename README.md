# AVA-ARCH

Exploratory character-level analysis for ancient script corpora. This is an
initial implementation, not a decipherment system or a production-ready
service.

## Install and run

Python 3.10 or later:

```bash
python -m pip install -e '.[test]'
python -m unittest discover -s tests -v
ava-arch analyze --text 'abab' --window-size 2
ava-arch analyze --script inscription.txt
uvicorn ava_arch.api:app --host 127.0.0.1 --port 8000
```

Files passed to `--script` must be UTF-8. Output is JSON. The service provides
interactive OpenAPI documentation at <http://127.0.0.1:8000/docs>.

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H 'Content-Type: application/json' \
  -d '{"text":"abab","alpha":2,"window_size":2}'
```

`POST /generate` accepts e.g. `{"alphabet":"abc","length":20,"seed":7}`;
the alphabet must contain unique characters. `/ws/analyze` accepts the same
JSON objects as `/analyze`, and returns one analysis per message. Invalid
messages receive an error object; subsequent messages may still be sent.
`entropy_windows` provides data for a heatmap, not a rendered visualization.

Alternatively, run `docker compose up --build`; the API is bound to localhost
on port 8000. `docker build -t ava-arch .` builds the image separately.

## Methods and limitations

The unit of analysis is a Unicode **code point**, including spaces, punctuation
and newlines. No Unicode normalization, grapheme segmentation, transliteration
or language-specific preprocessing is performed. Choose and document corpus
preprocessing before comparing results.

For empirical symbol frequencies \(p_i\), Shannon entropy is
\(H=-\sum_i p_i\log_2 p_i\), and Rényi entropy is
\(H_\alpha=(1-\alpha)^{-1}\log_2\sum_i p_i^\alpha\), with Shannon used
at the limit \(\alpha=1\). Values are in bits per symbol; they are not entropy
rates. The Markov matrix contains observed adjacent-symbol conditional
probabilities, without smoothing. Lempel–Ziv complexity here is the **LZ78
phrase count**, including a final incomplete phrase, not a normalized entropy
estimate. Windows are non-overlapping and the last may be shorter.

Synthetic sequences sample uniformly and independently from the supplied
alphabet; seeded generation is reproducible and is intended for tests, not as
a model of actual ancient writing. Input is limited to 10,000 code points.
Statistical results alone do not establish linguistic structure or decipherment.

## Scope and security

The present code covers basic statistics, synthetic data, a CLI, API and a
local container. It does **not** yet include neural training, graphical
visualizations, notebooks, databases or migrations, reports, model export,
benchmarks, release publishing, Kubernetes, or Hodgkin–Huxley simulation.
There is no authentication, persistence, TLS, rate limiting, or request-body
size enforcement before JSON parsing. Do not expose this service publicly
without implementing and configuring those protections.

## Deutsch

AVA-ARCH analysiert Zeichenfolgen mit Markov-Übergängen, Shannon- und
Rényi-Entropie sowie LZ78-Phrasenzählung. Die Installation und Beispiele stehen
oben. Die Ergebnisse sind explorativ und keine Entzifferung; die weiteren
geplanten Funktionen und Sicherheitsmaßnahmen sind noch nicht implementiert.
