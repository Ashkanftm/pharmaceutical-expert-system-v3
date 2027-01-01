import unittest
from dataclasses import replace

from pharma_expert.integrations import (
    LocalSourceRegistry,
    SourceVersionConflictError,
    ingest_local_text,
)


def source(version: str, content: bytes):
    return ingest_local_text(
        source_id="resource:registered",
        version=version,
        acquired_at="2026-12-20T08:00:00Z",
        content=content,
    )


class LocalSourceRegistryTests(unittest.TestCase):
    def test_partial_extraction_diagnostics_survive_sqlite_restart(self):
        import tempfile
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "partial.sqlite"
            original = ingest_local_text(
                source_id="resource:partial",
                version="v1",
                acquired_at="2026-12-21T08:00:00Z",
                content=b"  \n\t\n",
            )
            self.assertEqual(original.chunks, ())
            self.assertTrue(
                any("no indexable" in item for item in original.diagnostics)
            )

            LocalSourceRegistry(SQLiteAssessmentRepository(path)).register(original)
            reconstructed = LocalSourceRegistry(SQLiteAssessmentRepository(path)).get(
                "resource:partial", "v1"
            )

            self.assertIsNotNone(reconstructed)
            self.assertEqual(reconstructed, original)
            self.assertEqual(reconstructed.artifact.sha256, original.artifact.sha256)
            self.assertEqual(
                reconstructed.artifact.source_class, original.artifact.source_class
            )
            self.assertEqual(reconstructed.chunks, ())

    def test_registration_is_idempotent_for_exact_same_version_and_bytes(self):
        registry = LocalSourceRegistry()
        ingested = source("v1", b"Synthetic assay result.")

        created = registry.register(ingested)
        repeated = registry.register(ingested)

        self.assertTrue(created.created)
        self.assertFalse(repeated.created)
        self.assertIs(repeated.source, ingested)
        self.assertIsNone(created.predecessor_version)
        self.assertNotEqual(
            created.ingestion_event.event_id, repeated.ingestion_event.event_id
        )
        self.assertEqual(repeated.ingestion_event.outcome, "duplicate")
        self.assertEqual(registry.get("resource:registered", "v1"), ingested)
        self.assertEqual(len(registry.list_versions("resource:registered")), 1)
        events = registry.list_ingestion_events("resource:registered")
        self.assertEqual([event.outcome for event in events], ["created", "duplicate"])

    def test_source_class_survives_sqlite_reconstruction(self):
        import tempfile
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source-class.sqlite"
            original = ingest_local_text(
                source_id="fixture:source-class",
                version="v1",
                acquired_at="2026-12-21T08:00:00Z",
                content=b"Synthetic source-class preservation.",
                source_class="synthetic_test",
            )
            LocalSourceRegistry(SQLiteAssessmentRepository(path)).register(original)
            restored = LocalSourceRegistry(SQLiteAssessmentRepository(path)).get(
                "fixture:source-class", "v1"
            )

        self.assertIsNotNone(restored)
        self.assertEqual(restored.artifact.source_class, "synthetic_test")
        self.assertEqual(restored.artifact, original.artifact)

    def test_changed_content_requires_a_new_version_and_preserves_history(self):
        registry = LocalSourceRegistry()
        first = source("v1", b"Synthetic assay result.")
        second = source("v2", b"Synthetic revised assay result.")

        one = registry.register(first)
        two = registry.register(second)

        self.assertNotEqual(first.artifact.sha256, second.artifact.sha256)
        self.assertEqual(two.predecessor_version, "v1")
        self.assertIs(registry.get("resource:registered", "v1"), first)
        self.assertIs(registry.get("resource:registered", "v2"), second)
        self.assertEqual(
            [
                item.source.artifact.version
                for item in registry.list_versions("resource:registered")
            ],
            ["v1", "v2"],
        )
        self.assertTrue(one.created)
        self.assertEqual(
            registry.list_versions("resource:registered")[0].status, "superseded"
        )
        self.assertEqual(two.status, "current")

    def test_withdrawn_version_survives_reconstruction_without_promoting_evidence(self):
        import tempfile
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sources.sqlite"
            repository = SQLiteAssessmentRepository(path)
            registry = LocalSourceRegistry(repository)
            first = registry.register(source("v1", b"Original synthetic content."))
            second = registry.register(
                ingest_local_text(
                    source_id="resource:registered",
                    version="v2",
                    acquired_at="2026-12-21T08:00:00Z",
                    content=b"Corrected synthetic content.",
                )
            )
            self.assertEqual(
                registry.list_versions("resource:registered")[0].status, "superseded"
            )
            self.assertEqual(second.status, "current")
            self.assertEqual(
                first.source.artifact.sha256,
                source("v1", b"Original synthetic content.").artifact.sha256,
            )

            withdrawn = registry.withdraw(
                "resource:registered", "v1", reason="source withdrawn"
            )
            self.assertEqual(withdrawn.status, "withdrawn")
            restored = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            statuses = {
                item.source.artifact.version: item.status
                for item in restored.list_versions("resource:registered")
            }
            self.assertEqual(statuses, {"v1": "withdrawn", "v2": "current"})
            self.assertEqual(
                restored.get("resource:registered", "v1").artifact.sha256,
                first.source.artifact.sha256,
            )

    def test_reconstruction_fails_closed_for_missing_predecessor_and_invalid_lifecycle(
        self,
    ):
        import sqlite3
        import tempfile
        from contextlib import closing
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sources.sqlite"
            registry = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            registry.register(source("v1", b"Original synthetic content."))
            registry.register(
                ingest_local_text(
                    source_id="resource:registered",
                    version="v2",
                    acquired_at="2026-12-21T08:00:00Z",
                    content=b"Corrected synthetic content.",
                )
            )
            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    "UPDATE source_versions SET predecessor_version='missing' WHERE source_id=? AND version=?",
                    ("resource:registered", "v2"),
                )
            with self.assertRaisesRegex(ValueError, "predecessor is missing"):
                LocalSourceRegistry(SQLiteAssessmentRepository(path))

            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    "UPDATE source_versions SET predecessor_version='v1' WHERE source_id=? AND version=?",
                    ("resource:registered", "v2"),
                )
                connection.execute(
                    "UPDATE source_lifecycle SET status='corrupt' WHERE source_id=? AND version=?",
                    ("resource:registered", "v2"),
                )
            with self.assertRaisesRegex(ValueError, "lifecycle is missing or invalid"):
                LocalSourceRegistry(SQLiteAssessmentRepository(path))

            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    "UPDATE source_lifecycle SET status='current' WHERE source_id=? AND version=?",
                    ("resource:registered", "v1"),
                )
                connection.execute(
                    "UPDATE source_lifecycle SET status='current' WHERE source_id=? AND version=?",
                    ("resource:registered", "v2"),
                )
            with self.assertRaisesRegex(ValueError, "multiple current versions"):
                LocalSourceRegistry(SQLiteAssessmentRepository(path))

            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    "UPDATE source_lifecycle SET status='current' WHERE source_id=? AND version=?",
                    ("resource:registered", "v2"),
                )
                connection.execute(
                    "UPDATE source_lifecycle SET status='superseded' WHERE source_id=? AND version=?",
                    ("resource:registered", "v1"),
                )
                connection.execute(
                    "DELETE FROM source_versions WHERE source_id=? AND version=?",
                    ("resource:registered", "v1"),
                )
            with self.assertRaisesRegex(ValueError, "predecessor is missing"):
                LocalSourceRegistry(SQLiteAssessmentRepository(path))

    def test_reconstruction_rejects_current_version_with_persisted_successor(self):
        import sqlite3
        import tempfile
        from contextlib import closing
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sources.sqlite"
            registry = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            registry.register(source("v1", b"Original synthetic content."))
            registry.register(
                ingest_local_text(
                    source_id="resource:registered",
                    version="v2",
                    acquired_at="2026-12-21T08:00:00Z",
                    content=b"Corrected synthetic content.",
                )
            )
            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    "UPDATE source_lifecycle SET status='current' WHERE source_id=? AND version=?",
                    ("resource:registered", "v1"),
                )
                connection.execute(
                    "UPDATE source_lifecycle SET status='withdrawn' WHERE source_id=? AND version=?",
                    ("resource:registered", "v2"),
                )
            with self.assertRaisesRegex(
                ValueError, "current source version has a successor"
            ):
                LocalSourceRegistry(SQLiteAssessmentRepository(path))

    def test_reconstruction_rejects_ingestion_event_digest_mismatch(self):
        import sqlite3
        import tempfile
        from contextlib import closing
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sources.sqlite"
            registry = LocalSourceRegistry(SQLiteAssessmentRepository(path))
            registry.register(source("v1", b"Original synthetic content."))
            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    "UPDATE source_ingestion_events SET source_sha256=?",
                    ("0" * 64,),
                )
            with self.assertRaisesRegex(ValueError, "event digest is inconsistent"):
                LocalSourceRegistry(SQLiteAssessmentRepository(path))

    def test_same_version_cannot_be_rebound_to_changed_bytes(self):
        registry = LocalSourceRegistry()
        registry.register(source("v1", b"Original synthetic content."))

        with self.assertRaisesRegex(SourceVersionConflictError, "different content"):
            registry.register(source("v1", b"Changed synthetic content."))

        self.assertEqual(
            registry.get("resource:registered", "v1").artifact.content,
            b"Original synthetic content.",
        )
        self.assertEqual(len(registry.list_versions("resource:registered")), 1)

    def test_registration_revalidates_supplied_digest_and_chunk_integrity(self):
        registry = LocalSourceRegistry()
        valid = source("v1", b"Integrity checked source.")
        forged_artifact = valid.artifact.__class__(
            valid.artifact.source_id,
            valid.artifact.version,
            valid.artifact.media_type,
            valid.artifact.acquired_at,
            valid.artifact.source_class,
            valid.artifact.parser_version,
            valid.artifact.content,
            "0" * 64,
            valid.artifact.byte_size,
        )
        forged = valid.__class__(forged_artifact, valid.chunks)

        with self.assertRaisesRegex(ValueError, "integrity validation"):
            registry.register(forged)
        self.assertEqual(registry.list_versions("resource:registered"), ())

    def test_registration_rejects_invalid_chunk_offsets_and_duplicate_locators(self):
        valid = source("v1", b"first line\nsecond line")
        first, second = valid.chunks
        invalid_offset = replace(first, byte_start=-1)
        duplicate_locator = replace(second, locator=first.locator)
        duplicate_ordinal = replace(second, ordinal=first.ordinal)
        overlapping_offset = replace(
            second, byte_start=first.byte_start, byte_end=first.byte_end
        )

        for chunks in (
            (invalid_offset, second),
            (first, duplicate_locator),
            (first, duplicate_ordinal),
            (first, overlapping_offset),
        ):
            with self.subTest(chunks=chunks):
                forged = valid.__class__(
                    valid.artifact, chunks, valid.diagnostics, valid.raw_artifact
                )
                with self.assertRaisesRegex(ValueError, "integrity validation"):
                    LocalSourceRegistry().register(forged)

    def test_versions_for_different_sources_do_not_share_predecessors(self):
        registry = LocalSourceRegistry()
        source_a = source("v1", b"A content")
        source_b = ingest_local_text(
            source_id="resource:other",
            version="v1",
            acquired_at="2026-12-20T08:00:00Z",
            content=b"B content",
        )

        registry.register(source_a)
        registration_b = registry.register(source_b)

        self.assertIsNone(registration_b.predecessor_version)

    def test_out_of_order_new_version_is_rejected_without_changing_latest(self):
        registry = LocalSourceRegistry()
        registry.register(source("v2", b"Current source content."))
        older = ingest_local_text(
            source_id="resource:registered",
            version="v1",
            acquired_at="2026-12-19T08:00:00Z",
            content=b"Old source content.",
        )

        with self.assertRaisesRegex(ValueError, "cannot precede"):
            registry.register(older)

        self.assertEqual(registry.latest("resource:registered").artifact.version, "v2")
        self.assertIsNone(registry.get("resource:registered", "v1"))

    def test_interrupted_source_registration_rolls_back_and_can_be_retried(self):
        import sqlite3
        import tempfile
        from contextlib import closing
        from pathlib import Path

        from pharma_expert.infrastructure.sqlite_repository import (
            SQLiteAssessmentRepository,
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "interrupted-registration.sqlite"
            repository = SQLiteAssessmentRepository(path)
            registry = LocalSourceRegistry(repository)
            candidate = source("v1", b"Atomic source registration fixture.")

            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute(
                    """
                    CREATE TRIGGER reject_source_event
                    BEFORE INSERT ON source_ingestion_events
                    BEGIN
                        SELECT RAISE(ABORT, 'simulated interrupted registration');
                    END
                    """
                )

            with self.assertRaisesRegex(
                sqlite3.IntegrityError, "simulated interrupted registration"
            ):
                registry.register(candidate)

            with closing(sqlite3.connect(path)) as connection:
                version_count = connection.execute(
                    "SELECT COUNT(*) FROM source_versions"
                ).fetchone()[0]
                lifecycle_count = connection.execute(
                    "SELECT COUNT(*) FROM source_lifecycle"
                ).fetchone()[0]
                event_count = connection.execute(
                    "SELECT COUNT(*) FROM source_ingestion_events"
                ).fetchone()[0]
            self.assertEqual((version_count, lifecycle_count, event_count), (0, 0, 0))
            self.assertEqual(registry.list_versions("resource:registered"), ())

            with closing(sqlite3.connect(path)) as connection, connection:
                connection.execute("DROP TRIGGER reject_source_event")

            retried = registry.register(candidate)
            self.assertTrue(retried.created)
            self.assertEqual(
                registry.get("resource:registered", "v1").artifact.sha256,
                candidate.artifact.sha256,
            )
            self.assertEqual(
                len(registry.list_ingestion_events("resource:registered")), 1
            )


if __name__ == "__main__":
    unittest.main()
