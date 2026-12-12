import tempfile
import unittest
from pathlib import Path

from ava_arch import ScriptProcessor


class ProcessorTests(unittest.TestCase):
    def test_normalization_and_file(self):
        processor = ScriptProcessor()
        self.assertEqual(processor.extract_characters("e\u0301 a"), ["é", "a"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.txt"
            path.write_text("e\u0301", encoding="utf-8")
            self.assertEqual(processor.load(path), "é")

    def test_seed_and_augmentation(self):
        processor = ScriptProcessor()
        self.assertEqual(processor.generate_synthetic(50, seed=42),
                         processor.generate_synthetic(50, seed=42))
        self.assertEqual(processor.augment("abc", 0), list("abc"))
        self.assertEqual(processor.augment("abc", 1), [])
        with self.assertRaises(ValueError):
            processor.generate_synthetic(2, alphabet=[])
        with self.assertRaises(ValueError):
            processor.augment("abc", -1)


if __name__ == "__main__":
    unittest.main()
