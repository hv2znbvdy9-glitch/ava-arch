import json
import subprocess
import sys
import unittest

from fastapi.testclient import TestClient

from ava_arch.api import app


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_api_and_validation(self):
        response = self.client.post("/analyze", json={"text": "abab", "window_size": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["shannon_entropy"], 1.0)
        self.assertEqual(len(response.json()["entropy_windows"]), 2)
        self.assertEqual(self.client.post("/analyze", json={"text": ""}).status_code, 422)
        self.assertEqual(self.client.post("/generate", json={
            "alphabet": "aa", "length": 2,
        }).status_code, 422)
        self.assertEqual(self.client.get("/docs").status_code, 200)

    def test_websocket_recovers_after_invalid_message(self):
        with self.client.websocket_connect("/ws/analyze") as websocket:
            websocket.send_text("not json")
            self.assertIn("error", websocket.receive_json())
            websocket.send_json({"text": "abba"})
            self.assertEqual(websocket.receive_json()["length"], 4)

    def test_cli(self):
        result = subprocess.run(
            [sys.executable, "-m", "ava_arch", "analyze", "--text", "abab"],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(json.loads(result.stdout)["shannon_entropy"], 1.0)
        invalid = subprocess.run(
            [sys.executable, "-m", "ava_arch", "analyze", "--text", ""],
            capture_output=True, text=True,
        )
        self.assertNotEqual(invalid.returncode, 0)


if __name__ == "__main__":
    unittest.main()
