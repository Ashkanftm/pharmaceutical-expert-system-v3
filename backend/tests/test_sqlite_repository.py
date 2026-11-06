import tempfile
import unittest
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock, patch

from pharma_expert.application import AssessmentWorkflow, DuplicateRecordError
from pharma_expert.domain import (
    AssessmentOutcome,
    AssessmentStatus,
    ClaimStatus,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
    MissingReason,
    MissingValue,
    Provenance,
    ProvenanceLink,
    QualityFlag,
    Quantity,
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
    UncertaintyLevel,
)
from pharma_expert.infrastructure import SQLiteAssessmentRepository

NOW = datetime(2026, 10, 27, 8, 0, tzinfo=UTC)


def evidence(record_id):
    return Evidence(
        record_id,
        EvidenceKind.DOCUMENT,
        f"Synthetic {record_id}",
        Provenance(
            "Synthetic source", f"https://example.test/{record_id}", NOW, "section 1"
        ),
        NOW,
    )


class SQLiteRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "assessment.sqlite3"

    def tearDown(self):
        self.temp.cleanup()

    def test_connection_setup_failure_closes_connection(self):
        repository = SQLiteAssessmentRepository(self.database)
        connection = Mock()
        connection.execute.side_effect = RuntimeError("setup failed")
        with patch("pharma_expert.infrastructure.sqlite_repository.sqlite3.connect", return_value=connection):
            with self.assertRaisesRegex(RuntimeError, "setup failed"):
                repository._connect()
        connection.close.assert_called_once_with()

    def test_derived_record_round_trip_retains_reconstruction_metadata(self):
        repository = SQLiteAssessmentRepository(self.database)
        item = ScientificRecord(
            "derived:one", RecordKind.DERIVED, "1", RecordNature.CALCULATION,
            SourceMetadata("synthetic", "fixture", "1", "Fixture"),
            provenance=(ProvenanceLink("experiment:one", "input", "a" * 64),),
            method_version="mean:1", parameters=(("scale", "1"),),
            assumptions=("synthetic",), source_kind="calculation",
            acquired_at="2026-01-01T00:00:00+00:00", technical_locator="fixture:one",
            calculation_method="mean", calculation_version="1",
            transformation_id="mean", transformation_version="1",
            expected_output_sha256="b" * 64,
        )
        repository.add_scientific_record(item)
        self.assertEqual(SQLiteAssessmentRepository(self.database).get_scientific_record(item.id), item)

    def test_records_survive_repository_reopen_and_preserve_domain_values(self):
        repository = SQLiteAssessmentRepository(self.database)
        workflow = AssessmentWorkflow(
            repository, clock=lambda: NOW, id_factory=lambda: "assessment-1"
        )
        item = evidence("e-1")
        workflow.register_evidence(item)
        workflow.register_evidence(evidence("e-2"))
        claim = workflow.submit_claim(
            "claim-1", "Synthetic bounded claim",
            (
                EvidenceClaimRelationship("e-1", "claim-1", EvidenceRelationshipType.SUPPORTS),
                EvidenceClaimRelationship("e-2", "claim-1", EvidenceRelationshipType.CONTRADICTS),
            )
        )
        conflict = EvidenceConflict(("e-1", "e-2"), "Synthetic sources differ")
        assessment = workflow.assess_claim(
            claim.id,
            outcome=AssessmentOutcome.MIXED,
            uncertainty=UncertaintyLevel.HIGH,
            rationale="Synthetic rationale",
            assessed_evidence_ids=("e-1", "e-2"),
            conflicts=(conflict,),
        )

        reopened = SQLiteAssessmentRepository(self.database)
        self.assertEqual(reopened.get_evidence("e-1"), item)
        self.assertEqual(reopened.get_claim("claim-1"), claim)
        self.assertEqual(reopened.get_claim("claim-1").status, ClaimStatus.UNDER_REVIEW)
        self.assertEqual(reopened.get_assessment("assessment-1"), assessment)
        self.assertEqual(
            reopened.get_assessment("assessment-1").status, AssessmentStatus.COMPLETED
        )

    def test_scientific_record_round_trip_preserves_typed_values_and_provenance(self):
        repository = SQLiteAssessmentRepository(self.database)
        item = ScientificRecord(
            "experiment:one", RecordKind.EXPERIMENT, "1", RecordNature.MEASURED,
            SourceMetadata("synthetic", "fixture-1", "1", "Fixture"),
            (("concentration", Quantity(Decimal("1.25"), "mg", "mass")),
             ("limit", MissingValue(MissingReason.BELOW_DETECTION_LIMIT, Decimal("0.1"), "mg"))),
            (ProvenanceLink("resource:fixture", "derived_from"),),
            quality_flags=(QualityFlag("range_check", "info", "synthetic check"),),
            expected_output_sha256="a" * 64,
        )
        repository.add_scientific_record(item)
        self.assertEqual(SQLiteAssessmentRepository(self.database).get_scientific_record(item.id), item)
        import sqlite3
        from contextlib import closing

        from pharma_expert.infrastructure.scientific_record_codec import (
            encode_scientific_record,
        )

        with closing(sqlite3.connect(self.database)) as connection:
            payload = connection.execute(
                "SELECT record_json FROM scientific_records WHERE id=?", (item.id,)
            ).fetchone()[0]
        self.assertEqual(payload, encode_scientific_record(item))

    def test_scientific_record_invalid_write_does_not_create_row(self):
        repository = SQLiteAssessmentRepository(self.database)
        invalid = ScientificRecord(
            "experiment:invalid", RecordKind.EXPERIMENT, "1", RecordNature.MEASURED,
            SourceMetadata("synthetic", "fixture-1", "1", "Fixture"),
        )
        with self.assertRaises(Exception):
            with repository.transaction() as transaction:
                transaction.add_scientific_record(invalid)
                raise ValueError("reject write")
        self.assertIsNone(repository.get_scientific_record(invalid.id))

    def test_scientific_record_duplicate_and_transaction_rollback(self):
        repository = SQLiteAssessmentRepository(self.database)
        item = ScientificRecord(
            "experiment:rollback", RecordKind.EXPERIMENT, "1", RecordNature.OBSERVED,
            SourceMetadata("synthetic", "fixture", "1", "Fixture"),
        )
        with self.assertRaises(RuntimeError):
            with repository.transaction() as transaction:
                transaction.add_scientific_record(item)
                raise RuntimeError("rollback")
        self.assertIsNone(repository.get_scientific_record(item.id))
        repository.add_scientific_record(item)
        with self.assertRaises(Exception):
            repository.add_scientific_record(item)

    def test_empty_database_migrates_idempotently_and_preserves_existing_assessment_schema(self):
        first = SQLiteAssessmentRepository(self.database)
        first.add_evidence(evidence("e-existing"))
        second = SQLiteAssessmentRepository(self.database)
        self.assertEqual(second.get_evidence("e-existing"), evidence("e-existing"))
        self.assertIsNone(first.get_scientific_record("experiment:none"))
        self.assertIsNone(second.get_scientific_record("experiment:none"))
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(self.database)) as connection, connection:
            self.assertEqual(connection.execute("SELECT version FROM schema_version").fetchone()[0], 2)

    def test_duplicate_ids_are_rejected(self):
        repository = SQLiteAssessmentRepository(self.database)
        item = evidence("e-1")
        repository.add_evidence(item)
        with self.assertRaisesRegex(DuplicateRecordError, "already exists"):
            repository.add_evidence(item)

    def test_optional_provenance_and_evidence_lifecycle_round_trip(self):
        repository = SQLiteAssessmentRepository(self.database)
        item = Evidence(
            "e-new", EvidenceKind.DOCUMENT, "Synthetic corrected source",
            Provenance("Source", "https://example.test/new", NOW, source_version="2", source_digest="sha256:fixture", processing_context="manual synthetic transcription"),
            NOW, EvidenceStatus.CORRECTED, "e-old",
        )
        repository.add_evidence(item)
        self.assertEqual(SQLiteAssessmentRepository(self.database).get_evidence("e-new"), item)

    def test_missing_parent_directory_is_rejected_without_creating_it(self):
        missing = Path(self.temp.name) / "not-created" / "records.sqlite3"
        with self.assertRaisesRegex(ValueError, "parent directory must already exist"):
            SQLiteAssessmentRepository(missing)
        self.assertFalse(missing.parent.exists())

    def test_database_path_must_be_a_file_not_a_directory(self):
        with self.assertRaisesRegex(ValueError, "must name a file"):
            SQLiteAssessmentRepository(self.temp.name)

    def test_memory_database_is_rejected_for_persistent_adapter(self):
        with self.assertRaisesRegex(ValueError, "file path is required"):
            SQLiteAssessmentRepository(":memory:")
        with self.assertRaisesRegex(ValueError, "file path is required"):
            SQLiteAssessmentRepository(Path(":memory:"))

    def test_existing_database_with_unrelated_tables_is_not_modified(self):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute("CREATE TABLE owner_data (value TEXT)")
            connection.execute("INSERT INTO owner_data VALUES ('preserve me')")
        with self.assertRaisesRegex(ValueError, "unrelated tables"):
            SQLiteAssessmentRepository(self.database)
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(
                connection.execute("SELECT value FROM owner_data").fetchone()[0],
                "preserve me",
            )
            self.assertIsNone(
                connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='evidence'"
                ).fetchone()
            )

    def test_corrupt_existing_file_is_rejected_and_preserved(self):
        original = b"owner data that is not a SQLite database"
        self.database.write_bytes(original)
        with self.assertRaisesRegex(ValueError, "not a readable SQLite"):
            SQLiteAssessmentRepository(self.database)
        self.assertEqual(self.database.read_bytes(), original)

    def test_incompatible_existing_schema_is_rejected_without_modification(self):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute(
                "CREATE TABLE claims (id TEXT PRIMARY KEY, unrelated TEXT NOT NULL)"
            )
            connection.execute("INSERT INTO claims VALUES ('owner-row', 'preserve me')")
        with self.assertRaisesRegex(ValueError, "schema is incompatible"):
            SQLiteAssessmentRepository(self.database)
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(
                connection.execute(
                    "SELECT unrelated FROM claims WHERE id='owner-row'"
                ).fetchone()[0],
                "preserve me",
            )
            self.assertIsNone(
                connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='evidence'"
                ).fetchone()
            )

    def test_existing_tables_without_relationship_constraints_are_rejected(self):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.executescript(
                """
                CREATE TABLE evidence (id TEXT PRIMARY KEY, record_json TEXT NOT NULL);
                CREATE TABLE claims (id TEXT PRIMARY KEY, record_json TEXT NOT NULL);
                CREATE TABLE assessments (id TEXT PRIMARY KEY, claim_id TEXT NOT NULL, record_json TEXT NOT NULL);
                INSERT INTO claims VALUES ('owner-row', '{}');
                """
            )
        with self.assertRaisesRegex(ValueError, "schema is incompatible"):
            SQLiteAssessmentRepository(self.database)
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(
                connection.execute("SELECT id FROM claims").fetchone()[0], "owner-row"
            )

    def test_composite_primary_key_schema_is_rejected_without_modification(self):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute(
                "CREATE TABLE claims (id TEXT NOT NULL, record_json TEXT NOT NULL, PRIMARY KEY (id, record_json))"
            )
            connection.execute("INSERT INTO claims VALUES ('owner-row', 'preserve me')")
        with self.assertRaisesRegex(ValueError, "schema is incompatible"):
            SQLiteAssessmentRepository(self.database)
        with closing(sqlite3.connect(self.database)) as connection:
            self.assertEqual(
                connection.execute(
                    "SELECT record_json FROM claims WHERE id='owner-row'"
                ).fetchone()[0],
                "preserve me",
            )
            self.assertIsNone(
                connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='evidence'"
                ).fetchone()
            )

    def test_invalid_schema_does_not_create_other_tables(self):
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(self.database)) as connection, connection:
            connection.execute("CREATE TABLE assessments (owner_value TEXT)")
        with self.assertRaisesRegex(ValueError, "schema is incompatible"):
            SQLiteAssessmentRepository(self.database)
        with closing(sqlite3.connect(self.database)) as connection:
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
        self.assertEqual(tables, {"assessments"})

    def test_record_json_uses_stable_sorted_keys(self):
        import sqlite3
        from contextlib import closing

        repository = SQLiteAssessmentRepository(self.database)
        repository.add_evidence(evidence("e-stable"))
        with closing(sqlite3.connect(self.database)) as connection:
            record = connection.execute(
                "SELECT record_json FROM evidence WHERE id=?", ("e-stable",)
            ).fetchone()[0]
        self.assertEqual(
            record,
            __import__("json").dumps(__import__("json").loads(record), sort_keys=True),
        )

    def test_resolves_relative_database_path_to_absolute_path(self):
        import os

        previous = Path.cwd()
        try:
            os.chdir(self.temp.name)
            repository = SQLiteAssessmentRepository(
                Path(".") / "nested" / ".." / self.database.name
            )
        finally:
            os.chdir(previous)
        self.assertTrue(repository.database_path.is_absolute())
        self.assertEqual(repository.database_path, self.database.resolve())

    @unittest.skipUnless(
        __import__("os").name == "posix", "POSIX file modes are not available"
    )
    def test_new_database_file_is_created_with_owner_only_permissions(self):
        import stat

        SQLiteAssessmentRepository(self.database)
        self.assertEqual(stat.S_IMODE(self.database.stat().st_mode), 0o600)

    @unittest.skipUnless(
        __import__("os").name == "posix", "POSIX file modes are not available"
    )
    def test_existing_database_permissions_are_not_changed(self):
        import os
        import stat

        self.database.touch()
        os.chmod(self.database, 0o640)
        SQLiteAssessmentRepository(self.database)
        self.assertEqual(stat.S_IMODE(self.database.stat().st_mode), 0o640)


if __name__ == "__main__":
    unittest.main()
