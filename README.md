# ava-arch

AVA-ARCH is a Python baseline for ancient-script text analysis. It currently
provides character-frequency entropy, first-order character transitions, and a
JSON command-line interface. It treats each Unicode code point as a character;
it does not claim to identify scripts or train neural models.

## Install

Requires Python 3.10 or newer. Install the package locally with:

```shell
python -m pip install .
```

## Analyze text

```shell
ava-arch analyze inscription.txt
cat inscription.txt | ava-arch analyze -
```

The JSON result includes the character count, alphabet size, Shannon entropy,
Rényi entropy (order 2 by default), and observed transitions. Transition
probabilities are conditional on the source character. Spaces and punctuation
are included. To choose another positive Rényi order:

```shell
ava-arch analyze inscription.txt --renyi-alpha 3
```

The same command is available without installation as `python -m ava_arch`.

## Development

Run the standard-library test suite from the repository root:

```shell
python -m unittest discover -s tests
```

## Scope

This repository currently contains the AVA-ARCH analysis foundation only. The
dashboard, bots, mobile app, authentication, federation, marketplace,
monitoring, backup, and other satellite products described in the original
mega-build proposal are not implemented. They require separate requirements,
design, and security review rather than placeholder services presented as
production-ready.
