import json
import os
import subprocess
import sys
import threading
import time
import unittest
from http.client import HTTPConnection
from socket import socket

from pharma_expert.api.assessment_api import RequestValidationError
from pharma_expert.api.local_assessment import assess_local_request
from pharma_expert.api.local_server import create_server
from pharma_expert.application import InMemoryAssessmentRepository


def temporary_request(payload):
    return assess_local_request(
        payload,
        repository_factory=InMemoryAssessmentRepository,
        storage_mode="temporary_request_only",
    )


def payload():
    return {
        "evidence": [
            {
                "id": "e-1",
                "kind": "document",
                "summary": "Synthetic source summary",
                "provenance": {
                    "source_title": "Example",
                    "source_uri": "https://example.test/1",
                    "retrieved_at": "2026-10-27T08:00:00Z",
                    "locator": "section 1",
                },
                "recorded_at": "2026-10-27T08:00:00Z",
            }
        ],
        "claim": {
            "id": "c-1",
            "statement": "A bounded educational claim",
            "relationships": [{"evidence_id": "e-1", "relationship": "supports"}],
        },
        "assessment": {
            "outcome": "insufficient_evidence",
            "uncertainty": "high",
            "rationale": "The source alone is insufficient.",
            "assessed_evidence_ids": ["e-1"],
        },
    }


class LocalAssessmentTests(unittest.TestCase):
    def test_persistent_api_process_restart_preserves_records_and_rolls_back_invalid_request(
        self,
    ):
        import tempfile
        from pathlib import Path

        from pharma_expert.infrastructure import SQLiteAssessmentRepository

        def unused_loopback_port():
            with socket() as listener:
                listener.bind(("127.0.0.1", 0))
                return listener.getsockname()[1]

        def start_api(database, port):
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "pharma_expert.api.local_server",
                    "--port",
                    str(port),
                    "--database",
                    str(database),
                ],
                cwd=Path(__file__).resolve().parents[1],
                env={
                    **os.environ,
                    "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src"),
                },
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    self.fail(
                        f"test API exited during startup with code {process.returncode}"
                    )
                try:
                    connection = HTTPConnection("127.0.0.1", port, timeout=0.5)
                    try:
                        connection.request("GET", "/api/status")
                        response = connection.getresponse()
                        status = json.loads(response.read())
                        if response.status == 200:
                            return process, status
                    finally:
                        connection.close()
                except OSError:
                    time.sleep(0.05)
            process.terminate()
            process.wait(timeout=3)
            self.fail("test API did not become ready")

        def post(port, request):
            connection = HTTPConnection("127.0.0.1", port, timeout=3)
            try:
                connection.request(
                    "POST",
                    "/api/assessments",
                    json.dumps(request),
                    {"Content-Type": "application/json"},
                )
                response = connection.getresponse()
                return response.status, json.loads(response.read())
            finally:
                connection.close()

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "isolated-assessments.sqlite3"
            port = unused_loopback_port()
            process, status = start_api(database, port)
            try:
                self.assertEqual(status["storage"], "persistent_local_file")
                valid = payload()
                code, result = post(port, valid)
                self.assertEqual(code, 200)
                self.assertEqual(result["storage"], "persistent_local_file")
                self.assertEqual(
                    result["claim"]["evidence_ids"], [result["evidence"][0]["id"]]
                )
                self.assertEqual(
                    result["evidence"][0]["provenance"]["source_title"], "Example"
                )

                invalid = payload()
                invalid["evidence"][0]["id"] = "e-invalid"
                invalid["claim"]["id"] = "c-invalid"
                invalid["claim"]["relationships"] = [
                    {"evidence_id": "missing", "relationship": "supports"}
                ]
                code, error = post(port, invalid)
                self.assertEqual(code, 404)
                self.assertEqual(error["error"], "not_found")
            finally:
                process.terminate()
                process.wait(timeout=5)

            repository = SQLiteAssessmentRepository(database)
            self.assertIsNotNone(repository.get_evidence("e-1"))
            self.assertIsNone(repository.get_evidence("e-invalid"))
            self.assertIsNotNone(repository.get_claim("c-1"))
            self.assertIsNotNone(repository.get_assessment(result["assessment"]["id"]))

            restarted, status = start_api(database, port)
            try:
                self.assertEqual(status["storage"], "persistent_local_file")
                reopened = SQLiteAssessmentRepository(database)
                self.assertEqual(
                    reopened.get_claim("c-1").statement, valid["claim"]["statement"]
                )
                self.assertEqual(
                    reopened.get_evidence("e-1").provenance.source_title, "Example"
                )
                self.assertEqual(
                    reopened.get_assessment(result["assessment"]["id"]).rationale,
                    valid["assessment"]["rationale"],
                )
                self.assertIsNone(reopened.get_evidence("e-invalid"))
            finally:
                restarted.terminate()
                restarted.wait(timeout=5)

    def test_valid_result_links_provenance_uncertainty_and_notice(self):
        result = temporary_request(payload())
        self.assertEqual(result["claim"]["evidence_ids"], [result["evidence"][0]["id"]])
        self.assertEqual(result["assessment"]["status"], "inconclusive")
        self.assertEqual(result["assessment"]["uncertainty"], "high")
        self.assertEqual(result["evidence"][0]["provenance"]["source_title"], "Example")
        self.assertIn("does not process patient records", result["notice"])
        self.assertEqual(result["substantiation"], "not_validated")
        self.assertEqual(result["storage"], "temporary_request_only")
        self.assertEqual(result["example_status"], "synthetic_non_clinical")

    def test_missing_evidence_or_provenance_rejected(self):
        request = payload()
        request["claim"]["relationships"] = [
            {"evidence_id": "missing", "relationship": "supports"}
        ]
        from pharma_expert.application import RecordNotFoundError

        with self.assertRaises(RecordNotFoundError):
            temporary_request(request)
        request = payload()
        del request["evidence"][0]["provenance"]
        with self.assertRaises(RequestValidationError):
            temporary_request(request)

    def test_unlinked_assessed_evidence_rejected(self):
        request = payload()
        request["evidence"].append({**request["evidence"][0], "id": "e-2"})
        request["assessment"]["assessed_evidence_ids"] = ["e-2"]
        with self.assertRaises(RequestValidationError):
            temporary_request(request)

    def test_request_state_is_not_retained(self):
        first = temporary_request(payload())
        second = temporary_request(payload())
        self.assertNotEqual(first["assessment"]["id"], second["assessment"]["id"])
        self.assertEqual(first["storage"], "temporary_request_only")

    def test_persistent_repository_factory_keeps_each_request_record(self):
        import tempfile
        from pathlib import Path

        from pharma_expert.infrastructure import SQLiteAssessmentRepository

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "local-assessments.sqlite3"

            def factory():
                return SQLiteAssessmentRepository(database)

            first_payload = payload()
            second_payload = payload()
            second_payload["evidence"][0]["id"] = "e-2"
            second_payload["claim"]["id"] = "c-2"
            second_payload["claim"]["relationships"] = [
                {"evidence_id": "e-2", "relationship": "supports"}
            ]
            second_payload["assessment"]["assessed_evidence_ids"] = ["e-2"]
            first = assess_local_request(
                first_payload,
                repository_factory=factory,
                storage_mode="persistent_local_file",
            )
            second = assess_local_request(
                second_payload,
                repository_factory=factory,
                storage_mode="persistent_local_file",
            )
            self.assertEqual(first["storage"], "persistent_local_file")
            self.assertEqual(second["storage"], "persistent_local_file")
            repository = factory()
            self.assertIsNotNone(repository.get_claim("c-1"))
            self.assertIsNotNone(repository.get_claim("c-2"))
            self.assertIsNotNone(repository.get_assessment(first["assessment"]["id"]))
            self.assertIsNotNone(repository.get_assessment(second["assessment"]["id"]))

    def test_failed_persistent_request_rolls_back_earlier_valid_record(self):
        import tempfile
        from pathlib import Path

        from pharma_expert.infrastructure import SQLiteAssessmentRepository

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "local-assessments.sqlite3"

            def factory():
                return SQLiteAssessmentRepository(database)

            invalid = payload()
            invalid["claim"]["relationships"] = [
                {"evidence_id": "does-not-exist", "relationship": "supports"}
            ]
            from pharma_expert.application import RecordNotFoundError

            with self.assertRaises(RecordNotFoundError):
                assess_local_request(
                    invalid,
                    repository_factory=factory,
                    storage_mode="persistent_local_file",
                )
            repository = factory()
            self.assertIsNone(repository.get_evidence("e-1"))

    def test_concurrent_persistent_requests_keep_records_separate(self):
        import tempfile
        from concurrent.futures import ThreadPoolExecutor
        from pathlib import Path

        from pharma_expert.infrastructure import SQLiteAssessmentRepository

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "concurrent.sqlite3"

            def submit(index):
                request = payload()
                request["evidence"][0]["id"] = f"e-{index}"
                request["claim"]["id"] = f"c-{index}"
                request["claim"]["statement"] = f"Synthetic concurrent claim {index}"
                request["claim"]["relationships"] = [
                    {"evidence_id": f"e-{index}", "relationship": "supports"}
                ]
                request["assessment"]["assessed_evidence_ids"] = [f"e-{index}"]
                result = assess_local_request(
                    request,
                    repository_factory=lambda: SQLiteAssessmentRepository(database),
                    storage_mode="persistent_local_file",
                )
                return result["claim"]["statement"], result["evidence"][0]["id"]

            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(submit, range(20)))
            self.assertEqual(len(set(results)), 20)
            repository = SQLiteAssessmentRepository(database)
            for index in range(20):
                self.assertEqual(
                    repository.get_claim(f"c-{index}").statement,
                    f"Synthetic concurrent claim {index}",
                )
                self.assertIsNotNone(repository.get_evidence(f"e-{index}"))

    def test_http_contract_and_loopback_bind(self):
        server = create_server(0)
        self.assertEqual(server.server_address[0], "127.0.0.1")
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            connection = HTTPConnection(
                "127.0.0.1", server.server_address[1], timeout=3
            )
            connection.request(
                "POST",
                "/api/assessments",
                json.dumps(payload()),
                {"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            data = json.loads(response.read())
            self.assertEqual(response.status, 200)
            self.assertEqual(data["assessment"]["status"], "inconclusive")
            connection.request(
                "POST", "/api/assessments", "{}", {"Content-Type": "application/json"}
            )
            response = connection.getresponse()
            error = json.loads(response.read())
            self.assertEqual(response.status, 400)
            self.assertEqual(error["error"], "invalid_request")
            connection.request(
                "POST",
                "/api/assessments",
                json.dumps(payload()),
                {"Content-Type": "application/json", "Origin": "https://other.example"},
            )
            response = connection.getresponse()
            forbidden = json.loads(response.read())
            self.assertEqual(response.status, 403)
            self.assertEqual(forbidden["error"], "forbidden_origin")
            connection.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_server_defaults_to_temporary_storage_and_reports_persistent_mode(self):
        import tempfile
        from pathlib import Path

        temporary_server = create_server(0)
        self.assertEqual(temporary_server.server_address[0], "127.0.0.1")
        self.assertEqual(temporary_server.storage_mode, "temporary_request_only")
        self.assertEqual(
            temporary_server.repository_factory.__name__, "InMemoryAssessmentRepository"
        )
        temporary_server.server_close()

        with tempfile.TemporaryDirectory() as directory:
            server = create_server(0, str(Path(directory) / "records.sqlite3"))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                connection = HTTPConnection(
                    "127.0.0.1", server.server_address[1], timeout=3
                )
                connection.request("GET", "/api/status")
                response = connection.getresponse()
                status = json.loads(response.read())
                self.assertEqual(response.status, 200)
                self.assertEqual(status["storage"], "persistent_local_file")
                self.assertIn("persist", status["storage_notice"])
                self.assertIn("does not process patient records", status["notice"])
                connection.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()

    def test_invalid_database_cli_configuration_exits_cleanly(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            missing_database = Path(directory) / "missing" / "records.sqlite3"
            backend = Path(__file__).resolve().parents[1]
            environment = {**os.environ, "PYTHONPATH": str(backend / "src")}
            process = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pharma_expert.api.local_server",
                    "--port",
                    "0",
                    "--database",
                    str(missing_database),
                ],
                capture_output=True,
                text=True,
                env=environment,
                cwd=backend,
                timeout=10,
                check=False,
            )
            self.assertEqual(process.returncode, 2)
            self.assertIn(
                "database parent directory must already exist", process.stderr
            )
            self.assertNotIn("Traceback", process.stderr)

    def test_temporary_status_distinguishes_storage_notice_from_safety_notice(self):
        server = create_server(0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            connection = HTTPConnection(
                "127.0.0.1", server.server_address[1], timeout=3
            )
            connection.request("GET", "/api/status")
            response = connection.getresponse()
            status = json.loads(response.read())
            self.assertEqual(status["storage"], "temporary_request_only")
            self.assertIn("temporary", status["storage_notice"])
            self.assertIn("does not process patient records", status["notice"])
            connection.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_status_read_does_not_create_new_records_or_change_database_file(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "status-only.sqlite3"
            server = create_server(0, str(database))
            before = database.read_bytes()
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                connection = HTTPConnection(
                    "127.0.0.1", server.server_address[1], timeout=3
                )
                connection.request("GET", "/api/status")
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                response.read()
                connection.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
            self.assertEqual(database.read_bytes(), before)

    def test_persistent_storage_failure_returns_json_503(self):
        import tempfile
        from contextlib import contextmanager
        from pathlib import Path

        from pharma_expert.infrastructure import StorageUnavailableError

        class UnavailableRepository:
            @contextmanager
            def transaction(self):
                raise StorageUnavailableError("synthetic failure")
                yield

        with tempfile.TemporaryDirectory() as directory:
            server = create_server(0, str(Path(directory) / "records.sqlite3"))
            server.repository_factory = UnavailableRepository
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                connection = HTTPConnection(
                    "127.0.0.1", server.server_address[1], timeout=3
                )
                connection.request(
                    "POST",
                    "/api/assessments",
                    json.dumps(payload()),
                    {"Content-Type": "application/json"},
                )
                response = connection.getresponse()
                body = json.loads(response.read())
                self.assertEqual(response.status, 503)
                self.assertEqual(body["error"], "storage_unavailable")
                self.assertIn("storage is unavailable", body["message"])
                connection.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join()

    def test_unsupported_methods_return_json_405(self):
        server = create_server(0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            connection = HTTPConnection(
                "127.0.0.1", server.server_address[1], timeout=3
            )
            for method in ("PUT", "DELETE", "OPTIONS"):
                connection.request(method, "/api/assessments")
                response = connection.getresponse()
                body = json.loads(response.read())
                self.assertEqual(response.status, 405)
                self.assertEqual(body["error"], "method_not_allowed")
            connection.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
