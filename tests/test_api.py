import unittest
from io import BytesIO

from fastapi import HTTPException
from starlette.datastructures import UploadFile

from ava_arch.api.main import analyze, entropy, upload
from ava_arch.api.schemas import AnalysisRequest, EntropyRequest


class ApiTests(unittest.TestCase):
    def test_analysis_reuses_core_outputs(self):
        result = analyze(AnalysisRequest(text="abab"))
        self.assertEqual(result["length"], 4)
        self.assertEqual(result["markov"]["transition_total"], 3)
        self.assertEqual(result["entropy"]["shannon"], 1.0)
        self.assertTrue(result["patterns"])

    def test_entropy_request_rejects_non_finite_alpha(self):
        with self.assertRaises(ValueError):
            EntropyRequest(text="abc", renyi_alpha=float("inf"))
        with self.assertRaises(ValueError):
            AnalysisRequest(text="𓀀" * 300_000)
        self.assertAlmostEqual(
            entropy(EntropyRequest(text="abab", renyi_alpha=1))["renyi"],
            1.0,
        )

    def test_upload_rejects_invalid_utf8_and_oversized_content(self):
        import asyncio

        with self.assertRaises(HTTPException) as invalid:
            asyncio.run(upload(UploadFile(filename="bad.txt", file=BytesIO(b"\xff"))))
        self.assertEqual(invalid.exception.status_code, 400)

        with self.assertRaises(HTTPException) as oversized:
            asyncio.run(upload(UploadFile(
                filename="large.txt", file=BytesIO(b"x" * 1_000_001)
            )))
        self.assertEqual(oversized.exception.status_code, 413)


if __name__ == "__main__":
    unittest.main()
