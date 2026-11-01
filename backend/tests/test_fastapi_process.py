"""Real-process lifecycle checks for the canonical FastAPI entry point."""

import json
import os
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "backend" / "src"


def free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


class FastAPIProcessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.processes: list[subprocess.Popen[str]] = []

    def tearDown(self) -> None:
        for process in self.processes:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)

    def start(self, port: int, **environment: str) -> subprocess.Popen[str]:
        env = {
            **os.environ,
            "PYTHONPATH": str(SRC),
            "PHARMA_PORT": str(port),
            **environment,
        }
        process = subprocess.Popen(
            [sys.executable, "-m", "pharma_expert.api"],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self.processes.append(process)
        return process

    def wait_http(self, port: int, process: subprocess.Popen[str]) -> None:
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if process.poll() is not None:
                self.fail(
                    f"server exited early: {process.stdout.read() if process.stdout else ''}"
                )
            try:
                with urlopen(
                    f"http://127.0.0.1:{port}/health/ready", timeout=0.5
                ) as response:
                    if response.status == 200:
                        return
            except (OSError, URLError, HTTPError):
                time.sleep(0.05)
        self.fail("server did not become ready within 10 seconds")

    def test_start_health_error_logs_stop_and_restart(self) -> None:
        port = free_port()
        process = self.start(port)
        self.wait_http(port, process)
        with urlopen(f"http://127.0.0.1:{port}/health/live", timeout=2) as response:
            self.assertEqual(json.load(response), {"status": "alive"})
        request = Request(
            f"http://127.0.0.1:{port}/missing", headers={"X-Request-ID": "wp32-check-1"}
        )
        with self.assertRaises(HTTPError) as failure:
            urlopen(request, timeout=2)
        with failure.exception:
            body = json.load(failure.exception)
            self.assertEqual(failure.exception.code, 404)
            self.assertEqual(body["error"]["request_id"], "wp32-check-1")
        process.terminate()
        process.wait(timeout=5)
        self.assertIsNotNone(process.poll())
        restarted = self.start(port)
        self.wait_http(port, restarted)
        self.assertIsNone(restarted.poll())
        restarted.terminate()
        restarted.wait(timeout=5)
        output = process.stdout.read() if process.stdout else ""
        if process.stdout:
            process.stdout.close()
        if restarted.stdout:
            restarted.stdout.close()
        self.assertIn("wp32-check-1", output)
        self.assertNotIn("patient", output.lower())

    def test_invalid_configuration_fails_before_listener(self) -> None:
        port = free_port()
        process = self.start(port, PHARMA_HOST="0.0.0.0")
        output, _ = process.communicate(timeout=5)
        self.assertEqual(process.returncode, 2)
        self.assertIn("PHARMA_HOST must be 127.0.0.1", output)
        with socket.socket() as probe:
            self.assertNotEqual(probe.connect_ex(("127.0.0.1", port)), 0)


if __name__ == "__main__":
    unittest.main()
