"""Isolated PostgreSQL integration tests; provide PHARMA_TEST_POSTGRES_DSN."""

import os
import unittest
import uuid
from decimal import Decimal

from pharma_expert.application.assessment_workflow import DuplicateRecordError
from pharma_expert.domain import (
    MissingReason,
    MissingValue,
    Quantity,
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
)

DSN = os.environ.get("PHARMA_TEST_POSTGRES_DSN")


@unittest.skipUnless(
    DSN, "PHARMA_TEST_POSTGRES_DSN not set; PostgreSQL integration unavailable"
)
class PostgreSQLScientificRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from pharma_expert.infrastructure.postgres_repository import (
            PostgreSQLScientificRecordRepository,
        )

        cls.repository_type = PostgreSQLScientificRecordRepository

    def setUp(self):
        self.schema = "pharma_expert"
        from pharma_expert.infrastructure import postgres_repository

        self.original_schema = postgres_repository._SCHEMA
        postgres_repository._SCHEMA = f"pharma_expert_{uuid.uuid4().hex[:12]}"
        self.schema = postgres_repository._SCHEMA
        self.repository = self.repository_type(DSN)

    def tearDown(self):
        from pharma_expert.infrastructure import postgres_repository

        with self.repository._connect() as connection, connection.cursor() as cursor:
            cursor.execute(f"DROP SCHEMA {self.schema} CASCADE")
        postgres_repository._SCHEMA = self.original_schema

    @staticmethod
    def record(identifier="experiment:one"):
        return ScientificRecord(
            identifier,
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "fixture", "1", "Synthetic fixture"),
            values=(
                ("amount", Quantity(Decimal("1.25"), "mg", "mass")),
                ("missing", MissingValue(MissingReason.NOT_MEASURED)),
            ),
        )

    def test_empty_migration_and_idempotent_reinitialization(self):
        self.repository_type(DSN)
        self.repository_type(DSN)

    def test_typed_round_trip_duplicate_and_reopen(self):
        item = self.record()
        self.repository.add_scientific_record(item)
        self.assertEqual(self.repository.get_scientific_record(item.id), item)
        with self.assertRaises(DuplicateRecordError):
            self.repository.add_scientific_record(item)
        self.assertEqual(self.repository_type(DSN).get_scientific_record(item.id), item)

    def test_indexed_identity_mismatch_is_rejected(self):
        item = self.record()
        self.repository.add_scientific_record(item)
        with self.repository._connect() as connection, connection.cursor() as cursor:
            cursor.execute(
                f"UPDATE {self.schema}.scientific_records SET version = %s WHERE id = %s",
                ("2", item.id),
            )
        with self.assertRaisesRegex(ValueError, "identity is inconsistent"):
            self.repository.get_scientific_record(item.id)

    def test_invalid_write_is_rejected_without_mutation(self):
        item = self.record()
        object.__setattr__(item, "values", (("invalid", object()),))
        with self.assertRaisesRegex(ValueError, "unsupported canonical value"):
            self.repository.add_scientific_record(item)
        self.assertIsNone(self.repository.get_scientific_record(item.id))

    def test_transaction_rollback(self):
        first = self.record("experiment:rollback-a")
        second = self.record("experiment:rollback-b")
        with self.assertRaises(RuntimeError):
            with self.repository.transaction() as transaction:
                transaction.add_scientific_record(first)
                transaction.add_scientific_record(second)
                raise RuntimeError("synthetic rollback")
        self.assertIsNone(self.repository.get_scientific_record(first.id))
        self.assertIsNone(self.repository.get_scientific_record(second.id))

    def test_schema_constraints_reject_invalid_rows(self):
        with self.repository._connect() as connection, connection.cursor() as cursor:
            with self.assertRaises(Exception):
                cursor.execute(
                    f"INSERT INTO {self.schema}.scientific_records(id, version, record_json) VALUES ('bad', '1', '[]'::jsonb)"
                )


if __name__ == "__main__":
    unittest.main()
