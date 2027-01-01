import ast
import importlib.util
import inspect
import unittest
from pathlib import Path
from typing import get_type_hints
from unittest.mock import Mock, patch

from pharma_expert.api import local_server
from pharma_expert.application import AssessmentRepository, InMemoryAssessmentRepository
from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
    AuthorizationRequest,
)
from pharma_expert.infrastructure import SQLiteAssessmentRepository

SOURCE = Path(__file__).resolve().parents[1] / "src" / "pharma_expert"


class _PermitAllTestAuthorization:
    def authorize(self, request: AuthorizationRequest) -> AuthorizationDecision:
        return AuthorizationDecision(
            f"test-permit:{request.request_id}",
            AuthorizationOutcome.PERMIT,
            "TEST_AUTHORIZATION_PERMIT",
            "Test-only authorization permit.",
            "test-policy-v1",
        )


def extract_imports(source: str, module: str, is_package: bool = False) -> set[str]:
    package = module if is_package else module.rpartition(".")[0]
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                base = importlib.util.resolve_name("." * node.level + base, package)
            if base:
                found.add(base)
                found.update(
                    f"{base}.{alias.name}" for alias in node.names if alias.name != "*"
                )
    return found


def imported_modules(path: Path) -> set[str]:
    relative = path.relative_to(SOURCE)
    parts = list(relative.with_suffix("").parts)
    is_package = parts[-1] == "__init__"
    if is_package:
        parts.pop()
    module = ".".join(["pharma_expert", *parts])
    return extract_imports(path.read_text(encoding="utf-8"), module, is_package)


def matches(modules: set[str], prefixes: set[str]) -> set[str]:
    return {
        name
        for name in modules
        if any(name == p or name.startswith(p + ".") for p in prefixes)
    }


class ArchitectureBoundaryTests(unittest.TestCase):
    def test_import_extraction_resolves_python_import_forms(self):
        source = """
import pharma_expert.infrastructure.config as config, os.path
from pharma_expert.infrastructure import sqlite_repository as store
from ..infrastructure.config import Settings
from . import local_assessment
if False:
    import pharma_expert.api.app
def nested():
    from .. import composition
"""
        found = extract_imports(source, "pharma_expert.api.local_server")
        self.assertTrue(
            {
                "pharma_expert.infrastructure.config",
                "os.path",
                "pharma_expert.infrastructure.sqlite_repository",
                "pharma_expert.infrastructure.config.Settings",
                "pharma_expert.api.local_assessment",
                "pharma_expert.api.app",
                "pharma_expert.composition",
            }
            <= found
        )
        self.assertIn(
            "pharma_expert.infrastructure.config",
            extract_imports(
                "from .config import Settings", "pharma_expert.infrastructure", True
            ),
        )

    def test_infrastructure_does_not_depend_on_outer_layers(self):
        forbidden = {
            f"pharma_expert.{name}"
            for name in (
                "api",
                "composition",
                "identity",
                "integrations",
                "knowledge",
                "reporting",
                "scientific",
            )
        }
        for path in (SOURCE / "infrastructure").rglob("*.py"):
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(matches(imported_modules(path), forbidden))
        for statement in (
            "import pharma_expert.api.app",
            "from .. import composition",
            "if True:\n    from pharma_expert.reporting import x",
        ):
            with self.subTest(statement=statement):
                self.assertTrue(
                    matches(
                        extract_imports(
                            statement, "pharma_expert.infrastructure.example"
                        ),
                        forbidden,
                    )
                )

    def test_adapters_match_repository_protocol(self):
        methods = {
            name: value
            for name, value in vars(AssessmentRepository).items()
            if not name.startswith("_") and inspect.isfunction(value)
        }
        self.assertTrue(methods)
        for adapter in (InMemoryAssessmentRepository, SQLiteAssessmentRepository):
            for name, contract in methods.items():
                with self.subTest(adapter=adapter.__name__, method=name):
                    implementation = getattr(adapter, name)
                    self.assertTrue(callable(implementation))
                    self.assertEqual(
                        inspect.signature(implementation), inspect.signature(contract)
                    )
                    self.assertEqual(
                        get_type_hints(implementation), get_type_hints(contract)
                    )

    def test_only_composition_selects_configuration_and_adapters(self):
        forbidden = {
            "pharma_expert.infrastructure.config",
            "pharma_expert.infrastructure.sqlite_repository",
            "pharma_expert.infrastructure.postgres_repository",
            "pharma_expert.infrastructure.Settings",
            "pharma_expert.infrastructure.SQLiteAssessmentRepository",
            "pharma_expert.application.InMemoryAssessmentRepository",
            "pharma_expert.application.assessment_workflow.InMemoryAssessmentRepository",
        }
        for path in SOURCE.rglob("*.py"):
            if path.is_relative_to(SOURCE / "composition") or path in {
                SOURCE / "infrastructure" / "__init__.py",
                SOURCE / "infrastructure" / "config.py",
                SOURCE / "infrastructure" / "sqlite_repository.py",
                SOURCE / "application" / "__init__.py",
                SOURCE / "application" / "assessment_workflow.py",
            }:
                continue
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(matches(imported_modules(path), forbidden))

    def test_storage_adapters_do_not_import_each_other(self):
        for adapter, other in (("sqlite", "postgres"), ("postgres", "sqlite")):
            with self.subTest(adapter=adapter):
                modules = imported_modules(
                    SOURCE / "infrastructure" / f"{adapter}_repository.py"
                )
                self.assertFalse(
                    matches(
                        modules, {f"pharma_expert.infrastructure.{other}_repository"}
                    )
                )

    def test_every_runtime_module_importing_concrete_runtime_types_is_composition(self):
        concrete = {
            "pharma_expert.infrastructure.config.Settings",
            "pharma_expert.infrastructure.sqlite_repository.SQLiteAssessmentRepository",
            "pharma_expert.infrastructure.sqlite_repository.StorageUnavailableError",
            "pharma_expert.application.assessment_workflow.InMemoryAssessmentRepository",
        }
        allowed_reexports = {
            SOURCE / "application" / "__init__.py",
            SOURCE / "infrastructure" / "__init__.py",
        }
        for path in SOURCE.rglob("*.py"):
            if path.is_relative_to(SOURCE / "composition") or path in allowed_reexports:
                continue
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(matches(imported_modules(path), concrete))

    def test_composition_selects_adapters_and_api_delegates_wiring(self):
        composition = imported_modules(SOURCE / "composition" / "__init__.py")
        self.assertIn("pharma_expert.infrastructure.config", composition)
        self.assertIn("pharma_expert.infrastructure.sqlite_repository", composition)
        runtime = Mock(repository_factory=Mock(), storage_mode="test-mode")
        server = Mock()
        with (
            patch.object(
                local_server, "compose_local_assessment", return_value=runtime
            ) as compose,
            patch.object(local_server, "LocalThreadingHTTPServer", return_value=server),
        ):
            result = local_server.create_server(1234, "chosen.db")
        compose.assert_called_once_with("chosen.db")
        self.assertIs(result, server)
        self.assertIs(server.repository_factory, runtime.repository_factory)
        self.assertEqual(server.storage_mode, runtime.storage_mode)

    def test_local_server_delegates_runtime_construction_to_composition(self):
        with (
            patch(
                "pharma_expert.api.local_server.compose_local_assessment",
                return_value=Mock(repository_factory=Mock(), storage_mode="test-mode"),
            ) as compose,
            patch(
                "pharma_expert.api.local_server.LocalThreadingHTTPServer"
            ) as server_factory,
        ):
            local_server.create_server(1234, "selected.db")
        compose.assert_called_once_with("selected.db")
        server_factory.assert_called_once()

    def test_api_does_not_select_concrete_adapters_or_configuration(self):
        forbidden = {
            "pharma_expert.infrastructure.config",
            "pharma_expert.infrastructure.sqlite_repository",
            "pharma_expert.infrastructure.Settings",
            "pharma_expert.infrastructure.SQLiteAssessmentRepository",
            "pharma_expert.application.InMemoryAssessmentRepository",
        }
        for path in (SOURCE / "api").rglob("*.py"):
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(matches(imported_modules(path), forbidden))
                source = path.read_text(encoding="utf-8")
                tree = ast.parse(source)
                for node in ast.walk(tree):
                    if (
                        isinstance(node, ast.FunctionDef)
                        and node.name == "assess_local_request"
                    ):
                        self.assertTrue(
                            all(default is None for default in node.args.kw_defaults)
                        )

    def test_fastapi_runtime_is_supplied_by_composition(self):
        from pharma_expert.api.app import create_app

        runtime = Mock(repository_factory=Mock(), storage_mode="test-mode")
        with (
            patch(
                "pharma_expert.api.app.compose_local_assessment", return_value=runtime
            ) as compose,
            patch("pharma_expert.api.app.load_settings") as load_settings,
            patch("pharma_expert.api.app.configure_runtime") as configure_runtime,
        ):
            application = create_app()
            from fastapi.testclient import TestClient

            with TestClient(application) as client:
                self.assertEqual(client.get("/health/ready").status_code, 200)
        compose.assert_called_once_with(load_settings.return_value.database_path)
        configure_runtime.assert_called_once_with(load_settings.return_value)
        self.assertIs(
            application.state.runtime.repository_factory, runtime.repository_factory
        )

    def test_default_fastapi_app_uses_composition_runtime(self):
        from fastapi.testclient import TestClient

        from pharma_expert.api import app as app_module

        runtime = Mock(
            repository_factory=InMemoryAssessmentRepository,
            storage_mode="temporary_request_only",
        )
        with patch.object(
            app_module, "compose_local_assessment", return_value=runtime
        ) as compose:
            application = app_module.create_app(
                authorization_port=_PermitAllTestAuthorization()
            )
            response = TestClient(application).post(
                "/api/v1/assessments",
                json={
                    "evidence": [
                        {
                            "id": "e-1",
                            "kind": "document",
                            "summary": "Synthetic source",
                            "provenance": {
                                "source_title": "Source",
                                "source_uri": "https://example.test/source",
                                "retrieved_at": "2026-10-27T08:00:00Z",
                                "locator": "section 1",
                            },
                            "recorded_at": "2026-10-27T08:00:00Z",
                        }
                    ],
                    "claim": {
                        "id": "c-1",
                        "statement": "Claim",
                        "relationships": [
                            {"evidence_id": "e-1", "relationship": "supports"}
                        ],
                    },
                    "assessment": {
                        "outcome": "supported",
                        "uncertainty": "low",
                        "rationale": "Scoped",
                        "assessed_evidence_ids": ["e-1"],
                    },
                },
            )
        compose.assert_called_once_with(None)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["storage"], "temporary_request_only")

    def test_application_workflow_depends_on_abstraction_and_domain_only(self):
        for path in (SOURCE / "application").rglob("*.py"):
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(
                    matches(
                        imported_modules(path),
                        {
                            "pharma_expert.api",
                            "pharma_expert.infrastructure",
                            "pharma_expert.composition",
                        },
                    )
                )

    def test_domain_has_no_project_layer_dependencies(self):
        forbidden = {
            f"pharma_expert.{name}"
            for name in (
                "api",
                "application",
                "infrastructure",
                "identity",
                "knowledge",
                "integrations",
                "scientific",
                "reporting",
                "composition",
            )
        }
        for path in (SOURCE / "domain").rglob("*.py"):
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(matches(imported_modules(path), forbidden))

    def test_workflow_does_not_depend_on_transport_or_concrete_adapters(self):
        modules = imported_modules(SOURCE / "application" / "assessment_workflow.py")
        self.assertFalse(
            matches(
                modules,
                {
                    "pharma_expert.api",
                    "pharma_expert.infrastructure",
                    "pharma_expert.composition",
                },
            )
        )

    def test_runtime_package_does_not_import_tests_or_fixtures(self):
        for path in SOURCE.rglob("*.py"):
            with self.subTest(path=path.relative_to(SOURCE)):
                self.assertFalse(
                    matches(
                        imported_modules(path),
                        {"tests", "backend.tests", "pharma_expert.tests", "fixtures"},
                    )
                )

    def test_tests_are_outside_runtime_package(self):
        self.assertFalse((SOURCE / "tests").exists())
        self.assertTrue(Path(__file__).is_file())


if __name__ == "__main__":
    unittest.main()
