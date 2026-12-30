import threading
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pharma_expert.infrastructure import SQLiteAssessmentRepository
from pharma_expert.integrations import (
    LocalSourceRegistry,
    SourceVersionConflictError,
    ingest_local_text,
)


def make_source(source_id, version, text, acquired="2026-12-20T08:00:00Z"):
    return ingest_local_text(
        source_id=source_id,
        version=version,
        acquired_at=acquired,
        content=text.encode(),
    )


class SourceConcurrencyTests(unittest.TestCase):
    def run_parallel(self, path, sources):
        barrier = threading.Barrier(len(sources))
        results, errors = [], []

        def worker(source):
            try:
                registry = LocalSourceRegistry(SQLiteAssessmentRepository(path))
                barrier.wait(timeout=5)
                results.append(registry.register(source))
            except Exception as error:
                errors.append(error)

        threads = [
            threading.Thread(target=worker, args=(source,)) for source in sources
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=10)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        return results, errors

    def test_identical_registration_is_idempotent(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            results, errors = self.run_parallel(
                path, [make_source("resource:concurrent", "v1", "same")] * 2
            )
            self.assertEqual(len(results), 2)
            self.assertFalse(errors)
            self.assertEqual(
                len(SQLiteAssessmentRepository(path).list_source_versions(None)), 1
            )

    def test_conflicting_registration_cannot_overwrite(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            results, errors = self.run_parallel(
                path,
                [
                    make_source("resource:conflict", "v1", "one"),
                    make_source("resource:conflict", "v1", "two"),
                ],
            )
            self.assertEqual(len(results), 1)
            self.assertTrue(
                any(isinstance(error, SourceVersionConflictError) for error in errors)
            )

    def test_distinct_versions_and_sources_reconstruct(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            sources = [
                make_source("resource:versions", "v1", "one"),
                make_source("resource:versions", "v2", "two"),
                make_source("resource:other", "v1", "other"),
            ]
            results, errors = self.run_parallel(path, sources)
            self.assertEqual(len(results), 3)
            self.assertFalse(errors)
            rebuilt = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            version_history = rebuilt.list_versions("resource:versions")
            self.assertEqual(len(version_history), 2)
            roots = [
                item for item in version_history if item.predecessor_version is None
            ]
            successors = [
                item for item in version_history if item.predecessor_version is not None
            ]
            self.assertEqual(len(roots), 1)
            self.assertEqual(len(successors), 1)
            self.assertEqual(
                successors[0].predecessor_version, roots[0].source.artifact.version
            )
            self.assertEqual(roots[0].status, "superseded")
            self.assertEqual(successors[0].status, "current")
            self.assertEqual(
                {
                    item.source.artifact.version
                    for item in rebuilt.list_versions("resource:versions")
                },
                {"v1", "v2"},
            )
            self.assertEqual(
                rebuilt.get("resource:other", "v1").artifact.content, b"other"
            )

    def test_persistence_failure_does_not_advance_registry_and_retry_succeeds(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            repository = SQLiteAssessmentRepository(path)
            registry = LocalSourceRegistry(repository)
            source = make_source("resource:retry", "v1", "retry")
            original = repository.persist_source_registration
            calls = {"count": 0}

            def fail_once(*args):
                calls["count"] += 1
                if calls["count"] == 1:
                    raise RuntimeError("injected persistence failure")
                return original(*args)

            repository.persist_source_registration = fail_once
            with self.assertRaises(RuntimeError):
                registry.register(source)
            self.assertIsNone(registry.get("resource:retry", "v1"))
            repository.persist_source_registration = original
            self.assertTrue(registry.register(source).created)
            self.assertIsNotNone(
                LocalSourceRegistry(SQLiteAssessmentRepository(path)).get(
                    "resource:retry", "v1"
                )
            )

    def test_lifecycle_write_failure_rolls_back_and_retry_survives_reconstruction(
        self,
    ):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            repository = SQLiteAssessmentRepository(path)
            registry = LocalSourceRegistry(repository)
            first = registry.register(make_source("resource:atomic", "v1", "original"))
            second_source = make_source(
                "resource:atomic",
                "v2",
                "corrected",
                acquired="2026-12-21T08:00:00Z",
            )
            original_write = repository._write
            attempts = {"count": 0}

            def interrupt_after_source_insert(operation):
                def interrupted(connection):
                    result = operation(connection)
                    attempts["count"] += 1
                    if attempts["count"] == 1:
                        raise RuntimeError("injected interruption before commit")
                    return result

                return original_write(interrupted)

            repository._write = interrupt_after_source_insert
            with self.assertRaisesRegex(RuntimeError, "injected interruption"):
                registry.register(second_source)

            self.assertEqual(registry.latest("resource:atomic").artifact.version, "v1")
            self.assertEqual(
                [
                    item.source.artifact.version
                    for item in registry.list_versions("resource:atomic")
                ],
                ["v1"],
            )
            persisted_versions = SQLiteAssessmentRepository(path).list_source_versions(
                "resource:atomic"
            )
            self.assertEqual(
                [source.artifact.version for source, _ in persisted_versions], ["v1"]
            )

            repository._write = original_write
            retried = registry.register(second_source)
            self.assertTrue(retried.created)
            self.assertEqual(retried.predecessor_version, first.source.artifact.version)
            rebuilt = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            self.assertEqual(
                [
                    (item.source.artifact.version, item.status)
                    for item in rebuilt.list_versions("resource:atomic")
                ],
                [("v1", "superseded"), ("v2", "current")],
            )

    def test_separate_registry_instances_refresh_lifecycle_state(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            repository_a = SQLiteAssessmentRepository(path)
            repository_b = SQLiteAssessmentRepository(path)
            registry_a = LocalSourceRegistry(repository_a)
            registry_b = LocalSourceRegistry(repository_b)
            first = make_source("resource:cross-registry", "v1", "original")
            registry_a.register(first)
            registry_b.register(first)
            # A registry may not hold this version locally until it refreshes.
            fresh_registry = LocalSourceRegistry(repository_b)
            withdrawn = fresh_registry.withdraw(
                "resource:cross-registry", "v1", reason="withdrawn"
            )
            self.assertEqual(withdrawn.status, "withdrawn")
            registry_a.withdraw("resource:cross-registry", "v1", reason="withdrawn")

            self.assertEqual(
                registry_b.registration("resource:cross-registry", "v1").status,
                "withdrawn",
            )

            successor = make_source(
                "resource:cross-registry",
                "v2",
                "corrected",
                acquired="2026-12-21T08:00:00Z",
            )
            registry_a.register(successor)
            self.assertEqual(
                registry_b.registration("resource:cross-registry", "v1").status,
                "withdrawn",
            )
            self.assertEqual(
                registry_b.registration("resource:cross-registry", "v2").status,
                "current",
            )
            self.assertEqual(
                registry_b.list_ingestion_events("resource:cross-registry")[
                    -1
                ].source_version,
                "v2",
            )


if __name__ == "__main__":
    unittest.main()
