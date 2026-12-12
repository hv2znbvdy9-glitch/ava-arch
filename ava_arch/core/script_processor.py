"""Unicode-aware text preparation and deterministic synthetic samples."""

from __future__ import annotations

import random
import unicodedata


def normalize_script(text: str, *, form: str = "NFC") -> str:
    """Normalize Unicode without altering whitespace or removing characters."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if form not in {"NFC", "NFD", "NFKC", "NFKD"}:
        raise ValueError("form must be NFC, NFD, NFKC, or NFKD")
    return unicodedata.normalize(form, text)


def generate_synthetic_text(
    alphabet: str, length: int, *, seed: int | None = None
) -> str:
    """Generate a reproducible sequence of characters from an alphabet."""
    if not alphabet:
        raise ValueError("alphabet must not be empty")
    if length < 0:
        raise ValueError("length must be non-negative")
    generator = random.Random(seed)
    return "".join(generator.choice(alphabet) for _ in range(length))
