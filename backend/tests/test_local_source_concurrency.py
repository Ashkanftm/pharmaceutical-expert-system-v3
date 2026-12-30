import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from pharma_expert.infrastructure import SQLiteAssessmentRepository
from pharma_expert.integrations import (
    LocalSourceRegistry,
    SourceVersionConflictError,
    ingest_local_text,
)


def make(source_id: str, version: str, content: bytes):
    return ingest_local_text(
        source_id=source_id,
        version=version,
        acquired_at="2026-12-21T08:00:00Z",
        content=content,
    )


class ConcurrentSourceTests(unittest.TestCase):
    def run_concurrently(self, path: str, sources):
        def work(source):
            registry = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            try:
                return ("ok", registry.register(source))
            except Exception as error:  # noqa: BLE001
                return ("error", error)

        with ThreadPoolExecutor(max_workers=len(sources)) as pool:
            return list(pool.map(work, sources))

    def test_identical_registration_is_idempotent(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            item = make("resource:concurrent", "v1", b"same")
            results = self.run_concurrently(path, [item, item])
            self.assertEqual(sum(status == "ok" for status, _ in results), 2)
            restored = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            self.assertEqual(len(restored.list_versions("resource:concurrent")), 1)

    def test_conflicting_registration_cannot_overwrite(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            results = self.run_concurrently(
                path,
                [
                    make("resource:conflict", "v1", b"a"),
                    make("resource:conflict", "v1", b"b"),
                ],
            )
            errors = [value for status, value in results if status == "error"]
            self.assertEqual(len(errors), 1)
            self.assertIsInstance(errors[0], SourceVersionConflictError)
            restored = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            self.assertEqual(len(restored.list_versions("resource:conflict")), 1)

    def test_distinct_versions_and_unrelated_sources_reconstruct(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "sources.sqlite3")
            results = self.run_concurrently(
                path,
                [
                    make("resource:versions", "v1", b"a"),
                    make("resource:versions", "v2", b"b"),
                    make("resource:other", "v1", b"c"),
                ],
            )
            self.assertTrue(all(status == "ok" for status, _ in results))
            restored = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            versions = restored.list_versions("resource:versions")
            self.assertEqual(
                {item.source.artifact.version for item in versions}, {"v1", "v2"}
            )
            self.assertEqual(
                restored.list_versions("resource:other")[0].source.artifact.content,
                b"c",
            )


if __name__ == "__main__":
    unittest.main()
