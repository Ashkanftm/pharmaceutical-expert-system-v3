"""SQLite adapter for locally retained assessment records."""

import json
import os
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from pharma_expert.application.assessment_workflow import DuplicateRecordError
from pharma_expert.application.errors import (
    StorageUnavailableError as StorageUnavailableError,
)
from pharma_expert.domain import (
    Assessment,
    AssessmentOutcome,
    AssessmentStatus,
    Claim,
    ClaimStatus,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
    Provenance,
    ScientificRecord,
    UncertaintyLevel,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    decode_scientific_record,
    encode_scientific_record,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    encode_value as _encode,
)


class SQLiteAssessmentRepository:
    """Persist assessment records in a local SQLite file.

    The caller owns the file lifecycle. The database parent directory must exist;
    this adapter does not create arbitrary directories on the caller's behalf.
    """

    _SCHEMA_VERSION = 2

    def list_scientific_record_ids(self) -> tuple[str, ...]:
        try:
            with closing(self._connect()) as connection:
                with connection:
                    return tuple(row[0] for row in connection.execute("SELECT id FROM scientific_records ORDER BY id"))
        except sqlite3.OperationalError as error:
            raise StorageUnavailableError("local scientific-record storage is unavailable") from error

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path).expanduser().resolve()
        if Path(database_path).name == ":memory:":
            raise ValueError("a file path is required for persistent storage")
        if self.database_path.is_dir():
            raise ValueError("database path must name a file, not a directory")
        if not self.database_path.parent.is_dir():
            raise ValueError("database parent directory must already exist")
        if os.name == "posix" and not self.database_path.exists():
            try:
                descriptor = os.open(
                    self.database_path,
                    os.O_CREAT | os.O_EXCL | os.O_WRONLY,
                    0o600,
                )
            except FileExistsError:
                pass
            else:
                os.close(descriptor)
        self._validate_existing_schema()
        try:
            with closing(self._connect()) as connection:
                connection.execute("BEGIN IMMEDIATE")
                try:
                    existing = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
                    expected_tables = {"evidence", "claims", "assessments", "scientific_records", "schema_version"}
                    if existing and not existing.issubset(expected_tables):
                        raise ValueError("database contains unrelated tables; choose a dedicated database file")
                    known_v1 = {"evidence", "claims", "assessments", "scientific_records"}
                    if "schema_version" not in existing and existing and existing != known_v1:
                        raise ValueError("database schema is incompatible; refusing migration from unknown baseline")
                    if existing == known_v1:
                        required = {"evidence": {"id", "record_json"}, "claims": {"id", "record_json"}, "assessments": {"id", "claim_id", "record_json"}, "scientific_records": {"id", "version", "record_json"}}
                        for table, columns in required.items():
                            actual = {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}
                            if actual != columns:
                                raise ValueError("database schema is incompatible; refusing migration from unknown baseline")
                    connection.execute("CREATE TABLE IF NOT EXISTS evidence (id TEXT PRIMARY KEY, record_json TEXT NOT NULL)")
                    connection.execute("CREATE TABLE IF NOT EXISTS claims (id TEXT PRIMARY KEY, record_json TEXT NOT NULL)")
                    connection.execute("CREATE TABLE IF NOT EXISTS assessments (id TEXT PRIMARY KEY, claim_id TEXT NOT NULL REFERENCES claims(id), record_json TEXT NOT NULL)")
                    connection.execute("CREATE INDEX IF NOT EXISTS assessments_by_claim ON assessments(claim_id)")
                    if "scientific_records" not in existing:
                        connection.execute("CREATE TABLE scientific_records (id TEXT PRIMARY KEY, version TEXT NOT NULL, record_json TEXT NOT NULL, expected_output_sha256 TEXT)")
                    connection.execute("CREATE TABLE IF NOT EXISTS schema_version (singleton INTEGER PRIMARY KEY CHECK (singleton=1), version INTEGER NOT NULL CHECK (version>=0))")
                    if "schema_version" not in existing:
                        row = self._SCHEMA_VERSION if not existing else 1
                        connection.execute("INSERT INTO schema_version(singleton, version) VALUES (1, ?)", (row,))
                    else:
                        versions = connection.execute("SELECT version FROM schema_version WHERE singleton=1").fetchall()
                        if len(versions) != 1 or versions[0][0] not in (1, self._SCHEMA_VERSION):
                            raise ValueError("database schema version is unknown or incompatible; refusing migration")
                        row = versions[0][0]
                    columns = {item[1] for item in connection.execute("PRAGMA table_info(scientific_records)")}
                    if row == 1:
                        if "expected_output_sha256" in columns:
                            raise ValueError("database schema version is inconsistent; refusing migration")
                        connection.execute("ALTER TABLE scientific_records ADD COLUMN expected_output_sha256 TEXT")
                        connection.execute("UPDATE schema_version SET version=? WHERE singleton=1", (self._SCHEMA_VERSION,))
                    elif "expected_output_sha256" not in columns:
                        raise ValueError("database schema version is inconsistent; refusing migration")
                    connection.commit()
                except BaseException:
                    connection.rollback()
                    raise
            self._validate_initialized_schema()
        except sqlite3.Error as error:
            raise ValueError(
                "database file could not be opened or initialized"
            ) from error

    def _validate_existing_schema(self) -> None:
        if not self.database_path.exists():
            return
        try:
            with closing(sqlite3.connect(self.database_path, timeout=5)) as connection:
                existing = {
                    row[0]
                    for row in connection.execute(
                        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                    )
                }
        except sqlite3.Error as error:
            raise ValueError(
                "existing database file is not a readable SQLite database"
            ) from error
        expected = {"evidence", "claims", "assessments", "scientific_records", "schema_version"}
        if existing and not existing.issubset(expected):
            raise ValueError(
                "database contains unrelated tables; choose a dedicated database file"
            )
        required_columns = {
            "evidence": {"id", "record_json"},
            "claims": {"id", "record_json"},
            "assessments": {"id", "claim_id", "record_json"},
            "scientific_records": {"id", "version", "record_json", "expected_output_sha256"},
            "schema_version": {"singleton", "version"},
        }
        if existing and "schema_version" in existing:
            with closing(sqlite3.connect(self.database_path, timeout=5)) as connection:
                version_rows = connection.execute("SELECT version FROM schema_version WHERE singleton=1").fetchall()
                if version_rows == [(1,)]:
                    required_columns["scientific_records"] = {"id", "version", "record_json"}
        try:
            with closing(sqlite3.connect(self.database_path, timeout=5)) as connection:
                for table in existing:
                    table_info = list(connection.execute(f"PRAGMA table_info({table})"))
                    columns = {row[1] for row in table_info}
                    if columns != required_columns[table]:
                        raise ValueError(
                            "database schema is incompatible; choose a dedicated database file"
                        )
                    primary_key_columns = [
                        row[1]
                        for row in sorted(table_info, key=lambda row: row[5])
                        if row[5] > 0
                    ]
                    if primary_key_columns != (["singleton"] if table == "schema_version" else ["id"]):
                        raise ValueError(
                            "database schema is incompatible; choose a dedicated database file"
                        )
                    if table == "assessments":
                        foreign_keys = list(
                            connection.execute("PRAGMA foreign_key_list(assessments)")
                        )
                        if not any(
                            row[2:5] == ("claims", "claim_id", "id")
                            for row in foreign_keys
                        ):
                            raise ValueError(
                                "database schema is incompatible; choose a dedicated database file"
                            )
        except sqlite3.Error as error:
            raise ValueError(
                "existing database file has an unreadable schema"
            ) from error

    def _validate_initialized_schema(self) -> None:
        self._validate_existing_schema()

    def add_scientific_record(self, record: ScientificRecord) -> None:
        self._write(lambda connection: self._add_scientific_record_on(connection, record))

    @staticmethod
    def _add_scientific_record_on(connection: sqlite3.Connection, record: ScientificRecord) -> None:
        payload = encode_scientific_record(record)
        connection.execute(
            "INSERT INTO scientific_records(id, version, record_json, expected_output_sha256) VALUES (?, ?, ?, ?)",
            (record.id, record.version, payload, record.expected_output_sha256),
        )

    def get_scientific_record(self, record_id: str) -> ScientificRecord | None:
        try:
            with closing(self._connect()) as connection:
                with connection:
                    row = connection.execute(
                        "SELECT record_json, expected_output_sha256 FROM scientific_records WHERE id=?", (record_id,)
                    ).fetchone()
                    if not row:
                        return None
                    record = decode_scientific_record(row["record_json"])
                    if record.expected_output_sha256 != row["expected_output_sha256"]:
                        raise ValueError("stored scientific-record output digest is inconsistent")
                    return record
        except sqlite3.OperationalError as error:
            raise StorageUnavailableError("local scientific-record storage is unavailable") from error

    @contextmanager
    def transaction(self) -> Iterator["SQLiteAssessmentRepository._Transaction"]:
        """Group a multi-record workflow request into one database transaction."""
        try:
            with closing(self._connect()) as connection:
                with connection:
                    yield SQLiteAssessmentRepository._Transaction(self, connection)
        except sqlite3.OperationalError as error:
            raise StorageUnavailableError(
                "local assessment storage is unavailable"
            ) from error

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=5)
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
        except BaseException:
            connection.close()
            raise
        return connection

    class _Transaction:
        def __init__(
            self,
            repository: "SQLiteAssessmentRepository",
            connection: sqlite3.Connection,
        ) -> None:
            self.repository = repository
            self.connection = connection

        def add_evidence(self, evidence: Evidence) -> None:
            self.repository._insert_on(
                self.connection, "evidence", evidence.id, _encode(evidence)
            )

        def get_evidence(self, evidence_id: str) -> Evidence | None:
            data = self.repository._get_on(self.connection, "evidence", evidence_id)
            return _evidence(data) if data is not None else None

        def add_claim(self, claim: Claim) -> None:
            self.repository._insert_on(
                self.connection, "claims", claim.id, _encode(claim)
            )

        def get_claim(self, claim_id: str) -> Claim | None:
            data = self.repository._get_on(self.connection, "claims", claim_id)
            return _claim(data) if data is not None else None

        def add_assessment(self, assessment: Assessment) -> None:
            self.repository._add_assessment_on(self.connection, assessment)

        def add_scientific_record(self, record: ScientificRecord) -> None:
            self.repository._add_scientific_record_on(self.connection, record)

    def add_evidence(self, evidence: Evidence) -> None:
        self._insert("evidence", evidence.id, _encode(evidence))

    def get_evidence(self, evidence_id: str) -> Evidence | None:
        data = self._get("evidence", evidence_id)
        return _evidence(data) if data is not None else None

    def add_claim(self, claim: Claim) -> None:
        self._write(
            lambda connection: self._insert_on(
                connection, "claims", claim.id, _encode(claim)
            )
        )

    def get_claim(self, claim_id: str) -> Claim | None:
        data = self._get("claims", claim_id)
        return _claim(data) if data is not None else None

    def add_assessment(self, assessment: Assessment) -> None:
        self._write(lambda connection: self._add_assessment_on(connection, assessment))

    def get_assessment(self, assessment_id: str) -> Assessment | None:
        data = self._get("assessments", assessment_id)
        return _assessment(data) if data is not None else None

    def _insert(self, table: str, record_id: str, data: dict[str, Any]) -> None:
        self._write(
            lambda connection: self._insert_on(connection, table, record_id, data)
        )

    def _write(self, operation: Callable[[sqlite3.Connection], None]) -> None:
        try:
            with closing(self._connect()) as connection:
                with connection:
                    operation(connection)
        except sqlite3.OperationalError as error:
            raise StorageUnavailableError(
                "local assessment storage is unavailable"
            ) from error

    @staticmethod
    def _insert_on(
        connection: sqlite3.Connection, table: str, record_id: str, data: dict[str, Any]
    ) -> None:
        try:
            connection.execute(
                f"INSERT INTO {table} (id, record_json) VALUES (?, ?)",
                (record_id, json.dumps(data, sort_keys=True)),
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateRecordError(
                f"{table[:-1]} '{record_id}' already exists"
            ) from error

    def _add_assessment_on(
        self, connection: sqlite3.Connection, assessment: Assessment
    ) -> None:
        try:
            connection.execute(
                "INSERT INTO assessments (id, claim_id, record_json) VALUES (?, ?, ?)",
                (
                    assessment.id,
                    assessment.claim_id,
                    json.dumps(_encode(assessment), sort_keys=True),
                ),
            )
        except sqlite3.IntegrityError as error:
            if (
                connection.execute(
                    "SELECT 1 FROM claims WHERE id=?", (assessment.claim_id,)
                ).fetchone()
                is None
            ):
                raise ValueError(
                    f"claim '{assessment.claim_id}' does not exist"
                ) from error
            raise DuplicateRecordError(
                f"assessment '{assessment.id}' already exists"
            ) from error

    @staticmethod
    def _get_on(
        connection: sqlite3.Connection, table: str, record_id: str
    ) -> dict[str, Any] | None:
        row = connection.execute(
            f"SELECT record_json FROM {table} WHERE id=?", (record_id,)
        ).fetchone()
        return json.loads(row["record_json"]) if row is not None else None

    def _get(self, table: str, record_id: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect()) as connection:
                with connection:
                    return self._get_on(connection, table, record_id)
        except sqlite3.OperationalError as error:
            raise StorageUnavailableError(
                "local assessment storage is unavailable"
            ) from error


def _provenance(data: dict[str, Any]) -> Provenance:
    return Provenance(
        data["source_title"],
        data["source_uri"],
        datetime.fromisoformat(data["retrieved_at"]),
        data.get("locator"),
        data.get("source_version"),
        data.get("source_digest"),
        data.get("processing_context"),
    )

def _evidence(data: dict[str, Any]) -> Evidence:
    return Evidence(
        data["id"],
        EvidenceKind(data["kind"]),
        data["summary"],
        _provenance(data["provenance"]),
        datetime.fromisoformat(data["recorded_at"]),
        EvidenceStatus(data.get("status", "current")),
        data.get("supersedes_evidence_id"),
    )


def _claim(data: dict[str, Any]) -> Claim:
    return Claim(
        data["id"],
        data["statement"],
        tuple(data["evidence_ids"]),
        tuple(
            EvidenceClaimRelationship(
                item["evidence_id"], item["claim_id"],
                EvidenceRelationshipType(item["relationship"]),
            )
            for item in data.get("relationships", [])
        ),
        ClaimStatus(data["status"]),
    )


def _assessment(data: dict[str, Any]) -> Assessment:
    conflicts = tuple(
        EvidenceConflict(tuple(item["evidence_ids"]), item["description"])
        for item in data["conflicts"]
    )
    return Assessment(
        data["id"], data["claim_id"], AssessmentStatus(data["status"]),
        AssessmentOutcome(data["outcome"]) if data["outcome"] else None,
        UncertaintyLevel(data["uncertainty"]) if data["uncertainty"] else None,
        data["rationale"], tuple(data["assessed_evidence_ids"]), conflicts,
        datetime.fromisoformat(data["updated_at"]),
    )
