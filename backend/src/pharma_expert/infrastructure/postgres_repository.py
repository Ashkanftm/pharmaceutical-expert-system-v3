"""Canonical PostgreSQL adapter for versioned scientific records."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from pharma_expert.application.assessment_workflow import DuplicateRecordError
from pharma_expert.application.errors import StorageUnavailableError
from pharma_expert.domain import ScientificRecord
from pharma_expert.infrastructure.scientific_record_codec import (
    decode_scientific_record,
    encode_scientific_record,
)

_SCHEMA = "pharma_expert"
_VERSION = 2


class PostgreSQLScientificRecordRepository:
    """Persist records in a dedicated schema; connections are owned per operation."""

    def __init__(self, dsn: str) -> None:
        if not dsn.strip():
            raise ValueError("PostgreSQL DSN must not be blank")
        try:
            import psycopg
        except ImportError as error:
            raise RuntimeError("PostgreSQL storage requires psycopg[binary]") from error
        self._psycopg = psycopg
        self._dsn = dsn
        self._migrate()

    def _connect(self) -> Any:
        return self._psycopg.connect(self._dsn, options="-c search_path=pg_catalog")

    def _migrate(self) -> None:
        try:
            with self._connect() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT schema_name FROM information_schema.schemata WHERE schema_name = %s",
                        (_SCHEMA,),
                    )
                    exists = cursor.fetchone() is not None
                    if not exists:
                        cursor.execute(f"CREATE SCHEMA {_SCHEMA}")
                        cursor.execute(
                            f"CREATE TABLE {_SCHEMA}.schema_version (singleton SMALLINT PRIMARY KEY CHECK (singleton = 1), version INTEGER NOT NULL CHECK (version >= 0))"
                        )
                        cursor.execute(
                            f"CREATE TABLE {_SCHEMA}.scientific_records (id TEXT PRIMARY KEY, version TEXT NOT NULL, record_json JSONB NOT NULL CHECK (jsonb_typeof(record_json) = 'object'), expected_output_sha256 TEXT)"
                        )
                        cursor.execute(
                            f"INSERT INTO {_SCHEMA}.schema_version(singleton, version) VALUES (1, %s)",
                            (_VERSION,),
                        )
                    else:
                        cursor.execute(
                            "SELECT table_name FROM information_schema.tables WHERE table_schema = %s",
                            (_SCHEMA,),
                        )
                        if {row[0] for row in cursor.fetchall()} != {
                            "schema_version",
                            "scientific_records",
                        }:
                            raise ValueError(
                                "PostgreSQL scientific-record schema is incomplete or contains unexpected tables"
                            )
                        expected_columns = {
                            "schema_version": {"singleton", "version"},
                            "scientific_records": {
                                "id",
                                "version",
                                "record_json",
                                "expected_output_sha256",
                            },
                        }
                        for table, expected in expected_columns.items():
                            cursor.execute(
                                "SELECT column_name FROM information_schema.columns WHERE table_schema = %s AND table_name = %s",
                                (_SCHEMA, table),
                            )
                            if {row[0] for row in cursor.fetchall()} != expected:
                                raise ValueError(
                                    "PostgreSQL scientific-record schema columns are incompatible"
                                )
                        cursor.execute(
                            f"SELECT version FROM {_SCHEMA}.schema_version WHERE singleton = 1"
                        )
                        versions = cursor.fetchall()
                        if len(versions) != 1 or versions[0][0] not in (1, _VERSION):
                            raise ValueError(
                                "PostgreSQL scientific-record schema version is unknown or incompatible"
                            )
                        if versions[0][0] == 1:
                            cursor.execute(
                                f"ALTER TABLE {_SCHEMA}.scientific_records ADD COLUMN expected_output_sha256 TEXT"
                            )
                            cursor.execute(
                                f"UPDATE {_SCHEMA}.schema_version SET version = %s WHERE singleton = 1",
                                (_VERSION,),
                            )
        except self._psycopg.Error as error:
            raise StorageUnavailableError(
                "PostgreSQL scientific-record storage is unavailable"
            ) from error

    def add_scientific_record(self, record: ScientificRecord) -> None:
        payload = encode_scientific_record(record)
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute(
                    f"INSERT INTO {_SCHEMA}.scientific_records(id, version, record_json, expected_output_sha256) VALUES (%s, %s, %s::jsonb, %s)",
                    (record.id, record.version, payload, record.expected_output_sha256),
                )
        except self._psycopg.errors.UniqueViolation as error:
            raise DuplicateRecordError(
                f"scientific record '{record.id}' already exists"
            ) from error
        except self._psycopg.Error as error:
            raise StorageUnavailableError(
                "PostgreSQL scientific-record storage is unavailable"
            ) from error

    def list_scientific_record_ids(self) -> tuple[str, ...]:
        """Return deterministic record identifiers for adapter parity with SQLite."""
        connection = self._connect()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT id FROM {_SCHEMA}.scientific_records ORDER BY id"
                )
                return tuple(row[0] for row in cursor.fetchall())
        except self._psycopg.Error as error:
            raise StorageUnavailableError(
                "PostgreSQL scientific-record storage is unavailable"
            ) from error
        finally:
            connection.close()

    def list_scientific_records(self) -> tuple[ScientificRecord, ...]:
        """Return records in stable order and validate all indexed columns."""
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT id, version, record_json::text, expected_output_sha256 "
                    f"FROM {_SCHEMA}.scientific_records ORDER BY id"
                )
                records: list[ScientificRecord] = []
                for row in cursor.fetchall():
                    record = decode_scientific_record(row[2])
                    if record.id != row[0] or record.version != row[1]:
                        raise ValueError(
                            "stored scientific-record identity is inconsistent"
                        )
                    if record.expected_output_sha256 != row[3]:
                        raise ValueError(
                            "stored scientific-record output digest is inconsistent"
                        )
                    records.append(record)
                return tuple(records)
        except self._psycopg.Error as error:
            raise StorageUnavailableError(
                "PostgreSQL scientific-record storage is unavailable"
            ) from error

    def get_scientific_record(self, record_id: str) -> ScientificRecord | None:
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT id, version, record_json::text, expected_output_sha256 FROM {_SCHEMA}.scientific_records WHERE id = %s",
                    (record_id,),
                )
                row = cursor.fetchone()
                if not row:
                    return None
                record = decode_scientific_record(row[2])
                if record.id != row[0] or record.version != row[1]:
                    raise ValueError(
                        "stored scientific-record identity is inconsistent"
                    )
                if record.expected_output_sha256 != row[3]:
                    raise ValueError(
                        "stored scientific-record output digest is inconsistent"
                    )
                return record
        except self._psycopg.Error as error:
            raise StorageUnavailableError(
                "PostgreSQL scientific-record storage is unavailable"
            ) from error

    @contextmanager
    def transaction(
        self,
    ) -> Iterator[PostgreSQLScientificRecordRepository._Transaction]:
        try:
            with self._connect() as connection:
                yield self._Transaction(self, connection)
        except self._psycopg.errors.UniqueViolation as error:
            raise DuplicateRecordError("a scientific record already exists") from error
        except self._psycopg.Error as error:
            raise StorageUnavailableError(
                "PostgreSQL scientific-record storage is unavailable"
            ) from error

    class _Transaction:
        def __init__(
            self, repository: PostgreSQLScientificRecordRepository, connection: Any
        ) -> None:
            self._repository = repository
            self._connection = connection

        def add_scientific_record(self, record: ScientificRecord) -> None:
            payload = encode_scientific_record(record)
            with self._connection.cursor() as cursor:
                cursor.execute(
                    f"INSERT INTO {_SCHEMA}.scientific_records(id, version, record_json, expected_output_sha256) VALUES (%s, %s, %s::jsonb, %s)",
                    (record.id, record.version, payload, record.expected_output_sha256),
                )


def repository_from_environment() -> PostgreSQLScientificRecordRepository | None:
    """Select PostgreSQL only when its explicit DSN is configured."""
    import os

    dsn = os.environ.get("PHARMA_POSTGRES_DSN")
    return PostgreSQLScientificRecordRepository(dsn) if dsn else None
