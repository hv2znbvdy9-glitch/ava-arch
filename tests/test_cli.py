import json
import unittest
from io import StringIO
from unittest.mock import patch

from ava_arch.cli import main


class CliTests(unittest.TestCase):
    def test_analyze_reads_stdin_and_writes_json(self):
        output = StringIO()
        with patch("sys.stdin", StringIO("ab")), patch("sys.stdout", output):
            exit_code = main(["analyze", "-"])

        self.assertEqual(exit_code, 0)
        parsed = json.loads(output.getvalue())
        self.assertEqual(parsed["character_count"], 2)
        self.assertEqual(parsed["transitions"][0]["probability"], 1.0)


if __name__ == "__main__":
    unittest.main()
