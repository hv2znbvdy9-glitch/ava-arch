import asyncio
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from ava_arch import api
from ava_arch.api import app
from ava_arch.information_orbs import OrbCreate, OrbMerge, OrbStore
from ava_arch.interconnect import OrbEventHub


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

    def test_information_orbs_local_lifecycle(self):
        with tempfile.TemporaryDirectory() as directory:
            store = OrbStore(Path(directory) / "orbs.json")
            first = store.create(OrbCreate(
                serial="01610-TEST1",
                name="Testkugel",
                module="AVA",
                content="Lokaler Text",
                tags=["test"],
                links=[],
            ))
            second = store.create(OrbCreate(
                serial="01610-TEST2",
                name="Zweite Kugel",
                content="Zusätzliche Information",
            ))
            merged = store.merge("01610-TEST1", OrbMerge(source_serial="01610-TEST2"))
            self.assertIn("Zusammengeführt aus 01610-TEST2", merged["content"])
            self.assertIn("01610-TEST2", merged["links"])
            export = store.export()
            self.assertEqual(export["count"], 12)
            self.assertEqual(store.get(first["serial"])["name"], "Testkugel")
            store.delete(second["serial"])
            self.assertIsNone(store.get("01610-TEST2"))

    def test_information_orb_api(self):
        dashboard = self.client.get("/dashboard")
        self.assertEqual(dashboard.status_code, 200)
        self.assertIn("Informationskugeln", dashboard.text)
        exported = self.client.get("/orbs/export/json")
        self.assertEqual(exported.status_code, 200)
        self.assertIn("ava-arch/information-orbs", exported.text)

    def test_live_interconnect_updates_and_links_existing_orbs(self):
        serial = f"TEST-{uuid4().hex[:16]}"
        created = self.client.post("/orbs", json={
            "serial": serial, "name": "Live-Test", "module": "AVA",
        })
        self.assertEqual(created.status_code, 201)
        try:
            response = self.client.post("/interconnect/update", json={
                "sn": serial,
                "newData": {"status": "connected", "check": {"read_only": True}},
                "linkTo": "01610-0001",
            })
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["data"]["status"], "connected")
            self.assertTrue(response.json()["data"]["check"]["read_only"])
            self.assertIn("01610-0001", response.json()["links"])

            repeated = self.client.post("/interconnect/update", json={
                "sn": serial, "newData": {"status": "verified"}, "linkTo": "01610-0001",
            })
            self.assertEqual(repeated.status_code, 200)
            self.assertEqual(repeated.json()["data"]["status"], "verified")
            self.assertEqual(repeated.json()["links"].count("01610-0001"), 1)
            self.assertEqual(self.client.post("/interconnect/update", json={
                "sn": serial, "newData": {"test": "nope"}, "linkTo": "missing",
            }).status_code, 404)
            self.assertEqual(self.client.post("/interconnect/update", json={
                "sn": "missing", "newData": {},
            }).status_code, 404)
        finally:
            self.client.delete(f"/orbs/{serial}")

    def test_event_hub_fans_out_bounded_sse_messages(self):
        async def exercise():
            hub = OrbEventHub(queue_size=1)
            first = hub.subscribe()
            second = hub.subscribe()
            await hub.publish("kugel-changed", {"serial": "01610-0001"})
            await hub.publish("kugel-changed", {"serial": "01610-0002"})
            first_event = first.get_nowait()
            second_event = second.get_nowait()
            self.assertEqual(first_event[2]["serial"], "01610-0002")
            self.assertEqual(second_event[2]["serial"], "01610-0002")
            encoded = hub.encode(*first_event)
            self.assertIn("event: kugel-changed", encoded)
            self.assertIn('"serial":"01610-0002"', encoded)
            hub.unsubscribe(first)
            hub.unsubscribe(second)

        asyncio.run(exercise())

    def test_sse_endpoint_sends_snapshot_and_live_changes(self):
        class ConnectedRequest:
            async def is_disconnected(self):
                return False

        async def exercise():
            response = await api.interconnect_events(ConnectedRequest())
            self.assertEqual(response.media_type, "text/event-stream")
            self.assertEqual(response.headers["cache-control"], "no-cache")
            stream = response.body_iterator
            snapshot = await stream.__anext__()
            self.assertIn("event: snapshot", snapshot)
            await api.orb_events.publish("kugel-changed", {"serial": "01610-0001"})
            changed = await asyncio.wait_for(stream.__anext__(), timeout=1)
            self.assertIn("event: kugel-changed", changed)
            await stream.aclose()

        asyncio.run(exercise())


if __name__ == "__main__":
    unittest.main()
