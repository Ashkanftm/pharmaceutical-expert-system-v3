"""End-to-end synthetic check that owns its local API and Vite processes."""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable


def free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


class LocalProxyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        npm = shutil.which("npm") or shutil.which("npm.cmd")
        if npm is None:
            raise RuntimeError("npm is required for the Vite proxy integration test")

        # The checked-in Vite proxy intentionally targets the default API port.
        cls.api_port, cls.ui_port = 8000, 5173
        env = {**os.environ, "PYTHONPATH": str(ROOT / "backend" / "src")}
        cls.api = subprocess.Popen(
            [
                PYTHON,
                "-m",
                "pharma_expert.api.local_server",
                "--port",
                str(cls.api_port),
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        cls.ui = subprocess.Popen(
            [
                npm,
                "run",
                "dev",
                "--",
                "--host",
                "127.0.0.1",
                "--port",
                str(cls.ui_port),
                "--strictPort",
            ],
            cwd=ROOT / "frontend",
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        cls.base = f"http://127.0.0.1:{cls.ui_port}"
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if cls.api.poll() is not None or cls.ui.poll() is not None:
                raise RuntimeError("local API or Vite exited during startup")
            try:
                with urlopen(cls.base + "/api/status", timeout=1) as response:
                    if response.status == 200:
                        return
            except HTTPError as error:
                error.close()
                time.sleep(0.1)
            except (OSError, URLError):
                time.sleep(0.1)
        cls.tearDownClass()
        raise RuntimeError("local API and Vite did not become ready")

    @classmethod
    def tearDownClass(cls):
        for process in (cls.ui, cls.api):
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)

    def test_proxy_and_synthetic_assessment(self):
        with urlopen(self.base + "/", timeout=5) as response:
            self.assertEqual(response.status, 200)
        with urlopen(self.base + "/api/status", timeout=5) as response:
            self.assertEqual(json.load(response)["storage"], "temporary_request_only")
        payload = {
            "evidence": [
                {
                    "id": "proxy-e",
                    "kind": "document",
                    "summary": "Synthetic example",
                    "provenance": {
                        "source_title": "Synthetic source",
                        "source_uri": "https://example.test/source",
                        "retrieved_at": "2026-10-27T08:00:00Z",
                    },
                    "recorded_at": "2026-10-27T08:00:00Z",
                }
            ],
            "claim": {
                "id": "proxy-c",
                "statement": "Synthetic test claim",
                "relationships": [
                    {"evidence_id": "proxy-e", "relationship": "supports"}
                ],
            },
            "assessment": {
                "outcome": "insufficient_evidence",
                "uncertainty": "high",
                "rationale": "Synthetic test only.",
                "assessed_evidence_ids": ["proxy-e"],
            },
        }
        request = Request(
            self.base + "/api/assessments",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "Origin": self.base},
            method="POST",
        )
        with urlopen(request, timeout=5) as response:
            result = json.load(response)
            self.assertEqual(response.status, 200)
            self.assertIn("does not process patient records", result["notice"])
        payload["claim"]["relationships"] = [
            {"evidence_id": "missing", "relationship": "supports"}
        ]
        request = Request(
            self.base + "/api/assessments",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as failure:
            urlopen(request, timeout=5)
        with failure.exception:
            self.assertEqual(failure.exception.code, 404)
            self.assertEqual(json.load(failure.exception)["error"], "not_found")


if __name__ == "__main__":
    unittest.main()
