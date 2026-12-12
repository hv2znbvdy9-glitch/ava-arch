"""Unicode processing and reproducible synthetic data for structural studies."""

import random
import unicodedata
from collections.abc import Sequence
from pathlib import Path


class ScriptProcessor:
    """Normalize text and extract Unicode code points, not grapheme clusters."""

    def __init__(self, normalization: str = "NFC") -> None:
        if normalization not in {"NFC", "NFD", "NFKC", "NFKD"}:
            raise ValueError("unsupported Unicode normalization")
        self.normalization = normalization

    def normalize(self, text: str) -> str:
        """Apply the configured Unicode normalization form."""
        return unicodedata.normalize(self.normalization, text)

    def load(self, path: str | Path, encoding: str = "utf-8") -> str:
        """Read and normalize a local text file."""
        return self.normalize(Path(path).read_text(encoding=encoding))

    def extract_characters(self, text: str, keep_whitespace: bool = False) -> list[str]:
        """Extract normalized code points, optionally retaining whitespace."""
        return [char for char in self.normalize(text) if keep_whitespace or not char.isspace()]

    @staticmethod
    def generate_synthetic(
        length: int, alphabet: Sequence[str] = ("𐀀", "𐀁", "𐀂", "𐀃"),
        seed: int | None = None,
    ) -> str:
        """Generate uniformly sampled synthetic symbols; this is not historical data."""
        if not isinstance(length, int) or isinstance(length, bool) or length < 0:
            raise ValueError("length must be a non-negative integer")
        if not alphabet or any(not isinstance(char, str) or len(char) != 1 for char in alphabet):
            raise ValueError("alphabet must contain single Unicode code points")
        return "".join(random.Random(seed).choices(alphabet, k=length))

    @staticmethod
    def augment(sequence: Sequence[str], deletion_rate: float = 0.1, seed: int | None = None) -> list[str]:
        """Randomly delete symbols to simulate missing observations, not translation."""
        if not 0 <= deletion_rate <= 1:
            raise ValueError("deletion_rate must be between 0 and 1")
        rng = random.Random(seed)
        return [symbol for symbol in sequence if rng.random() >= deletion_rate]
