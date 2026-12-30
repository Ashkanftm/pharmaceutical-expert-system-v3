import json
import unittest
from unittest.mock import Mock

from pharma_expert.domain import (
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
)
from pharma_expert.infrastructure.postgres_repository import (
    PostgreSQLScientificRecordRepository,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    decode_scientific_record,
    encode_scientific_record,
)


class PostgreSQLScientificRecordAdapterUnitTests(unittest.TestCase):
    def test_adapter_writes_versioned_envelope(self):
        repository = object.__new__(PostgreSQLScientificRecordRepository)

        class Error(Exception):
            pass

        class UniqueViolation(Error):
            pass

        repository._psycopg = Mock(
            Error=Error, errors=Mock(UniqueViolation=UniqueViolation)
        )
        connection = Mock()
        connection.close = Mock()
        connection.__enter__ = Mock(return_value=connection)
        connection.__exit__ = Mock(return_value=False)
        cursor = Mock()
        cursor.__enter__ = Mock(return_value=cursor)
        cursor.__exit__ = Mock(return_value=False)
        connection.cursor.return_value = cursor
        repository._connect = Mock(return_value=connection)
        item = ScientificRecord(
            "experiment:adapter",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "adapter", "1", "Adapter test"),
        )
        repository.add_scientific_record(item)
        parameters = cursor.execute.call_args.args[1]
        encoded = json.loads(parameters[2])
        self.assertEqual(encoded["schema_version"], 2)
        self.assertEqual(decode_scientific_record(parameters[2]), item)

    def test_adapter_read_rejects_indexed_digest_mismatch(self):
        repository = object.__new__(PostgreSQLScientificRecordRepository)

        class Error(Exception):
            pass

        repository._psycopg = Mock(Error=Error)
        connection = Mock()
        connection.__enter__ = Mock(return_value=connection)
        connection.__exit__ = Mock(return_value=False)
        cursor = Mock()
        cursor.__enter__ = Mock(return_value=cursor)
        cursor.__exit__ = Mock(return_value=False)
        item = ScientificRecord(
            "experiment:read",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "read", "1", "Read test"),
        )
        payload = encode_scientific_record(item)
        cursor.fetchone.return_value = (item.id, item.version, payload, "0" * 64)
        connection.cursor.return_value = cursor
        repository._connect = Mock(return_value=connection)
        with self.assertRaisesRegex(ValueError, "output digest is inconsistent"):
            repository.get_scientific_record(item.id)

    def test_adapter_lists_scientific_record_ids_in_stable_order(self):
        repository = object.__new__(PostgreSQLScientificRecordRepository)
        repository._psycopg = Mock(Error=Exception)
        connection = Mock()
        connection.__enter__ = Mock(return_value=connection)
        connection.__exit__ = Mock(return_value=False)
        cursor = Mock()
        cursor.__enter__ = Mock(return_value=cursor)
        cursor.__exit__ = Mock(return_value=False)
        cursor.fetchall.return_value = [("record-a",), ("record-b",)]
        connection.cursor.return_value = cursor
        repository._connect = Mock(return_value=connection)
        self.assertEqual(
            repository.list_scientific_record_ids(), ("record-a", "record-b")
        )
        self.assertIn("ORDER BY id", cursor.execute.call_args.args[0])

    def test_adapter_list_ids_closes_connection_when_query_fails(self):
        from pharma_expert.application import StorageUnavailableError

        repository = object.__new__(PostgreSQLScientificRecordRepository)

        class Error(Exception):
            pass

        repository._psycopg = Mock(Error=Error)
        connection = Mock()
        connection.__enter__ = Mock(return_value=connection)
        connection.__exit__ = Mock(return_value=False)
        cursor = Mock()
        cursor.__enter__ = Mock(return_value=cursor)
        cursor.__exit__ = Mock(return_value=False)
        cursor.execute.side_effect = Error("synthetic connection failure")
        connection.cursor.return_value = cursor
        repository._connect = Mock(return_value=connection)

        with self.assertRaises(StorageUnavailableError):
            repository.list_scientific_record_ids()

        connection.close.assert_called_once()
