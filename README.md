# AVA-ARCH

AVA-ARCH is a Python toolkit for exploratory analysis of ancient-script
transcriptions. It currently provides Unicode normalization, character-level
Markov transitions, Shannon and Rényi entropy, a greedy Lempel–Ziv complexity
count, repeated n-gram discovery, text comparison, a command-line interface,
and a small HTTP API.

## Install

```shell
python -m pip install -e .
```

## Quick start

```python
from ava_arch.core.entropy_calculator import EntropyCalculator
from ava_arch.core.markov_analyzer import MarkovChain

text = "𓀀𓀁𓀀𓀂"
print(MarkovChain(text).analyze())
print(EntropyCalculator.analyze(text))
```

The CLI supports file analysis, comparison, synthetic text, and local API
serving:

```shell
ava-arch analyze inscription.txt
ava-arch compare tablet-a.txt tablet-b.txt
ava-arch generate 100 --seed 7
ava-arch serve
```

The API is documented automatically at `http://127.0.0.1:8000/docs` after
running `ava-arch serve`. It exposes `POST /analyze`, `/markov`, `/entropy`,
`/patterns`, and `/upload` (multipart field `file`), plus `GET /health` and a
`/ws/analyze` WebSocket.
JSON text inputs and uploaded UTF-8 files are limited to 1 MB. The server binds
to localhost by default; add authentication and deployment hardening before
exposing it to an untrusted network.

Repeated n-gram discovery is a deterministic statistical baseline, not a
trained CNN/LSTM model. Database persistence, model training/export, cloud
deployment manifests, and hosted CI workflows are not part of this initial
implementation.

## Tests

```shell
python -m unittest discover -s tests
```
