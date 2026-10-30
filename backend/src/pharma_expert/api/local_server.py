"""Loopback-only HTTP transport for the local assessment flow."""

import argparse
import json
import logging
import sys
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, cast
from urllib.parse import urlsplit

from pharma_expert.api.assessment_api import RequestValidationError
from pharma_expert.api.local_assessment import assess_local_request
from pharma_expert.application import AssessmentRepository
from pharma_expert.infrastructure import (
    SQLiteAssessmentRepository,
    StorageUnavailableError,
)
from pharma_expert.infrastructure.config import ConfigurationError, Settings
from pharma_expert.infrastructure.logging import configure_logging

logger = logging.getLogger("pharma_expert.api")


class LocalAssessmentServer(ThreadingHTTPServer):
    repository_factory: Any
    storage_mode: str


HOST = "127.0.0.1"
MAX_BODY = 64 * 1024
ALLOWED_ORIGIN = "http://127.0.0.1:5173"


def allowed_origin(value: str | None) -> bool:
    if value is None:
        return True
    parsed = urlsplit(value)
    return (
        parsed.scheme == "http"
        and parsed.hostname == HOST
        and parsed.port == 5173
        and parsed.path == ""
        and not parsed.query
        and not parsed.fragment
    )


def allowed_host(value: str | None) -> bool:
    if value is None:
        return False
    try:
        parsed = urlsplit("http://" + value)
        return (
            parsed.hostname == HOST
            and parsed.port is not None
            and not parsed.username
            and not parsed.password
        )
    except ValueError:
        return False


class LocalAssessmentHandler(BaseHTTPRequestHandler):
    @property
    def local_server(self) -> LocalAssessmentServer:
        if not isinstance(self.server, LocalAssessmentServer):
            raise RuntimeError("handler requires LocalAssessmentServer")
        return self.server

    def _send(self, status: int, body: dict[str, Any]) -> None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        if self.path != "/api/assessments":
            self._send(404, {"error": "not_found"})
            return
        if not allowed_origin(self.headers.get("Origin")):
            self._send(403, {"error": "forbidden_origin"})
            return
        if not allowed_host(self.headers.get("Host")):
            self._send(403, {"error": "forbidden_host"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                raise RequestValidationError(
                    "request size must be between 1 and 65536 bytes"
                )
            if (
                self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                != "application/json"
            ):
                raise RequestValidationError("Content-Type must be application/json")
            payload = json.loads(self.rfile.read(length))
            result = assess_local_request(
                payload,
                repository_factory=self.local_server.repository_factory,
                storage_mode=self.local_server.storage_mode,
            )
        except (ValueError, UnicodeDecodeError, RequestValidationError) as error:
            self._send(400, {"error": "invalid_request", "message": str(error)})
            return
        except StorageUnavailableError:
            self._send(
                503,
                {
                    "error": "storage_unavailable",
                    "message": "Local assessment storage is unavailable. Check the configured database file and try again.",
                },
            )
            return
        except Exception as error:
            logger.error("request_failed type=%r", type(error).__name__)
            self._send(
                500,
                {
                    "error": "internal_error",
                    "message": "The request could not be completed.",
                },
            )
            return
        self._send(200, result)

    def do_GET(self) -> None:
        if self.path == "/api/status":
            persistent = self.local_server.storage_mode == "persistent_local_file"
            self._send(
                200,
                {
                    "status": "ready",
                    "storage": self.local_server.storage_mode,
                    "notice": "Educational, non-clinical use only.",
                    "storage_notice": (
                        "Records persist in the locally configured database file; stop the service before deleting that file."
                        if persistent
                        else "Each submission is temporary and is not retained."
                    ),
                },
            )
        else:
            self._send(404, {"error": "not_found"})

    def do_PUT(self) -> None:
        self._send(
            405,
            {
                "error": "method_not_allowed",
                "message": "Use POST /api/assessments or GET /api/status.",
            },
        )

    def do_DELETE(self) -> None:
        self._send(
            405,
            {
                "error": "method_not_allowed",
                "message": "This local API does not delete records through HTTP.",
            },
        )

    def do_OPTIONS(self) -> None:
        self._send(
            405,
            {
                "error": "method_not_allowed",
                "message": "Cross-origin API access is not enabled.",
            },
        )


def create_server(
    port: int = 8000, database_path: str | None = None, host: str = HOST
) -> LocalAssessmentServer:
    if host != HOST:
        raise ValueError("server host must be 127.0.0.1")
    if database_path:
        repository = SQLiteAssessmentRepository(database_path)

        def persistent_repository_factory() -> SQLiteAssessmentRepository:
            return repository

        repository_factory_impl: Callable[[], AssessmentRepository] = (
            persistent_repository_factory
        )
        storage_mode = "persistent_local_file"
    else:
        from pharma_expert.application import InMemoryAssessmentRepository

        repository_factory_impl = cast(
            Callable[[], AssessmentRepository], InMemoryAssessmentRepository
        )
        storage_mode = "temporary_request_only"
    repository_factory: Callable[[], AssessmentRepository] = repository_factory_impl
    server = LocalAssessmentServer((HOST, port), LocalAssessmentHandler)
    server.repository_factory = repository_factory
    server.storage_mode = storage_mode
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Local educational assessment API")
    parser.add_argument("--port", type=int)
    parser.add_argument(
        "--database",
        help="opt in to local persistent SQLite storage; use synthetic data only",
    )
    args = parser.parse_args()
    try:
        settings = Settings.from_env(
            {
                **__import__("os").environ,
                **({"PHARMA_PORT": str(args.port)} if args.port is not None else {}),
                **({"PHARMA_DATABASE": args.database} if args.database else {}),
            }
        )
        configure_logging(settings.log_level)
        server = create_server(settings.port, settings.database_path, settings.host)
    except (ValueError, ConfigurationError) as error:
        print(f"Cannot start local assessment API: {error}", file=sys.stderr)
        raise SystemExit(2) from error
    with server:
        print(
            "Local assessment API listening on http://"
            + str(server.server_address[0])
            + ":"
            + str(server.server_address[1]),
            flush=True,
        )
        print(f"Storage mode: {server.storage_mode!r}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
