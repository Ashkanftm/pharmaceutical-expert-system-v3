"""Strict versioned scientific-record JSON codec."""

from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from pharma_expert.domain import (
    MissingReason,
    MissingValue,
    ProvenanceLink,
    QualityFlag,
    Quantity,
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
)

SCHEMA_NAME = "pharma-expert.scientific-record"
SCHEMA_VERSION = 2
_HEX = re.compile(r"[0-9a-f]{64}\Z")
_UTC_RFC3339 = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)\Z"
)
_ENVELOPE_FIELDS = frozenset(
    {
        "schema_name",
        "schema_version",
        "record_id",
        "record_version",
        "payload",
        "payload_sha256",
        "created_at",
    }
)
_ENVELOPE_METADATA_FIELDS = frozenset({"created_at", "supersedes_id"})
_FIELDS = set(ScientificRecord.__dataclass_fields__)
_PAYLOAD_FIELDS = _FIELDS - {"supersedes"}


def canonical_json_bytes(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError) as error:
        raise ValueError("value is not canonical JSON") from error


def _utc_timestamp(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timestamp must include an explicit timezone")
    return (
        value.astimezone(UTC).isoformat(timespec="microseconds").replace("+00:00", "Z")
    )


def _encode_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("decimal must be finite")
        return {"__type__": "decimal", "value": str(value)}
    if isinstance(value, Quantity):
        result = {
            "__type__": "quantity",
            "value": str(value.value),
            "unit": value.unit,
            "dimension": value.dimension,
            "original_value": str(value.original_value)
            if value.original_value is not None
            else None,
            "original_unit": value.original_unit,
        }
        return result
    if isinstance(value, MissingValue):
        return {
            "__type__": "missing",
            "reason": value.reason.value,
            "limit": str(value.limit) if value.limit is not None else None,
            "limit_unit": value.limit_unit,
        }
    if isinstance(value, datetime):
        return _utc_timestamp(value)
    if isinstance(value, (RecordKind, RecordNature, MissingReason)):
        return value.value
    if hasattr(value, "__dataclass_fields__"):
        return {
            name: _encode_value(getattr(value, name))
            for name in value.__dataclass_fields__
        }
    if isinstance(value, (tuple, list)):
        return [_encode_value(item) for item in value]
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise ValueError("canonical JSON object keys must be strings")
        return {key: _encode_value(item) for key, item in value.items()}
    if value is None or isinstance(value, (str, int, float, bool)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("non-finite numbers are forbidden")
        return value
    raise ValueError(f"unsupported canonical value: {type(value).__name__}")


def encode_value(value: Any) -> Any:
    """Encode supported values for the assessment repository's typed JSON rows."""
    return _encode_value(value)


def _record_payload(record: ScientificRecord) -> dict[str, Any]:
    raw = _encode_value(record)
    if not isinstance(raw, dict):
        raise ValueError("scientific record did not encode as a JSON object")
    raw.pop("supersedes")
    if record.acquired_at is not None:
        try:
            acquired = datetime.fromisoformat(record.acquired_at.replace("Z", "+00:00"))
        except ValueError as error:
            raise ValueError("acquired_at must be a valid RFC3339 timestamp") from error
        raw["acquired_at"] = _utc_timestamp(acquired)
    return raw


def encode_scientific_record(
    record: ScientificRecord, *, created_at: datetime | None = None
) -> str:
    payload = _record_payload(record)
    payload_bytes = canonical_json_bytes(payload)
    envelope: dict[str, Any] = {
        "schema_name": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "record_id": record.id,
        "record_version": record.version,
        "payload": payload,
        "payload_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        "created_at": _utc_timestamp(created_at or datetime.now(UTC)),
    }
    envelope["supersedes_id"] = record.supersedes
    envelope["envelope_sha256"] = hashlib.sha256(
        canonical_json_bytes(_envelope_metadata(envelope))
    ).hexdigest()
    return canonical_json_bytes(envelope).decode("utf-8")


def _envelope_metadata(envelope: dict[str, Any]) -> dict[str, Any]:
    return {key: envelope[key] for key in _ENVELOPE_METADATA_FIELDS}


def _pairs_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _decimal(value: Any) -> Decimal:
    if not isinstance(value, str):
        raise ValueError("decimal values must be strings")
    try:
        result = Decimal(value)
    except InvalidOperation as error:
        raise ValueError("invalid decimal value") from error
    if not result.is_finite():
        raise ValueError("decimal must be finite")
    return result


def _decode_value(value: Any) -> Any:
    if isinstance(value, list):
        return [_decode_value(item) for item in value]
    if not isinstance(value, dict):
        return value
    if "__type__" not in value:
        return {key: _decode_value(item) for key, item in value.items()}
    kind = value["__type__"]
    allowed = {
        "decimal": {"__type__", "value"},
        "quantity": {
            "__type__",
            "value",
            "unit",
            "dimension",
            "original_value",
            "original_unit",
        },
        "missing": {"__type__", "reason", "limit", "limit_unit"},
    }
    if kind not in allowed:
        raise ValueError("unknown tagged value")
    if set(value) != allowed[kind]:
        raise ValueError("unknown or missing tagged value fields")
    if kind == "decimal":
        return _decimal(value["value"])
    if kind == "quantity":
        original = value["original_value"]
        return Quantity(
            _decimal(value["value"]),
            value["unit"],
            value["dimension"],
            _decimal(original) if original is not None else None,
            value["original_unit"],
        )
    limit = value["limit"]
    return MissingValue(
        MissingReason(value["reason"]),
        _decimal(limit) if limit is not None else None,
        value["limit_unit"],
    )


def _decode_record(data: dict[str, Any], supersedes: str | None) -> ScientificRecord:
    if set(data) - _FIELDS:
        raise ValueError("unknown scientific record fields")
    required = _FIELDS - {
        "source_kind",
        "acquired_at",
        "technical_locator",
        "calculation_method",
        "calculation_version",
        "expected_output_sha256",
        "transformation_id",
        "transformation_version",
        "supersedes",
    }
    if required - set(data):
        raise ValueError("missing scientific record fields")
    if "supersedes" in data:
        raise ValueError("supersession is envelope metadata")
    source = data["source"]
    if (
        not isinstance(source, dict)
        or set(source) - set(SourceMetadata.__dataclass_fields__)
        or set(SourceMetadata.__dataclass_fields__) - set(source)
    ):
        raise ValueError("invalid source metadata fields")
    for key in ("provenance", "quality_flags"):
        expected = (
            set(ProvenanceLink.__dataclass_fields__)
            if key == "provenance"
            else set(QualityFlag.__dataclass_fields__)
        )
        if not isinstance(data[key], list) or any(
            not isinstance(item, dict) or set(item) - expected or expected - set(item)
            for item in data[key]
        ):
            raise ValueError(f"invalid {key} fields")
    values = data["values"]
    if not isinstance(values, list) or any(
        not isinstance(pair, list) or len(pair) != 2 for pair in values
    ):
        raise ValueError("invalid scientific record values")
    record = ScientificRecord(
        data["id"],
        RecordKind(data["kind"]),
        data["version"],
        RecordNature(data["nature"]),
        SourceMetadata(**source),
        tuple((pair[0], _decode_value(pair[1])) for pair in values),
        tuple(ProvenanceLink(**item) for item in data["provenance"]),
        supersedes,
        data.get("method_version"),
        tuple(tuple(item) for item in data.get("parameters", [])),
        tuple(data.get("assumptions", [])),
        tuple(QualityFlag(**item) for item in data["quality_flags"]),
        **{
            key: data[key]
            for key in _FIELDS
            - {
                "id",
                "kind",
                "version",
                "nature",
                "source",
                "values",
                "provenance",
                "supersedes",
                "method_version",
                "parameters",
                "assumptions",
                "quality_flags",
            }
            if key in data
        },
    )
    return record


def decode_legacy_v0_scientific_record(payload: str) -> ScientificRecord:
    try:
        data = json.loads(payload, object_pairs_hook=_pairs_no_duplicates)
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError("invalid legacy scientific record JSON") from error
    if (
        not isinstance(data, dict)
        or set(data) & _ENVELOPE_FIELDS
        or set(data) - _FIELDS
    ):
        raise ValueError("invalid legacy flat scientific record")
    decoded = {key: _decode_value(value) for key, value in data.items()}
    # Legacy rows stored supersedes inside the flat record.
    supersedes = decoded.pop("supersedes", None)
    return _decode_record(decoded, supersedes)


def decode_scientific_record(serialized: str) -> ScientificRecord:
    try:
        envelope = json.loads(
            serialized,
            object_pairs_hook=_pairs_no_duplicates,
            parse_constant=lambda _: (_ for _ in ()).throw(
                ValueError("non-finite JSON number")
            ),
        )
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError("invalid scientific record JSON") from error
    if not isinstance(envelope, dict):
        raise ValueError("scientific record must be a JSON object")
    if not (set(envelope) & {"schema_name", "schema_version"}):
        return decode_legacy_v0_scientific_record(serialized)
    schema_version = envelope["schema_version"]
    if type(schema_version) is not int or schema_version not in {1, SCHEMA_VERSION}:
        raise ValueError("unsupported scientific record schema version")
    allowed_envelope_fields = _ENVELOPE_FIELDS | {"supersedes_id"}
    if schema_version == SCHEMA_VERSION:
        allowed_envelope_fields |= {"envelope_sha256"}
    if set(envelope) - allowed_envelope_fields or allowed_envelope_fields - set(
        envelope
    ):
        raise ValueError("unknown or missing scientific record envelope fields")
    if (
        envelope["schema_name"] != SCHEMA_NAME
        or envelope["schema_version"] != schema_version
    ):
        raise ValueError("unsupported scientific record schema version")
    if (
        not isinstance(envelope["payload"], dict)
        or set(envelope["payload"]) - _PAYLOAD_FIELDS
        or _PAYLOAD_FIELDS - set(envelope["payload"])
    ):
        raise ValueError("unknown or missing scientific record payload fields")
    digest = envelope["payload_sha256"]
    if (
        not isinstance(digest, str)
        or not _HEX.fullmatch(digest)
        or hashlib.sha256(canonical_json_bytes(envelope["payload"])).hexdigest()
        != digest
    ):
        raise ValueError("scientific record payload digest mismatch")
    if schema_version == SCHEMA_VERSION:
        envelope_digest = envelope["envelope_sha256"]
        if (
            not isinstance(envelope_digest, str)
            or not _HEX.fullmatch(envelope_digest)
            or hashlib.sha256(
                canonical_json_bytes(_envelope_metadata(envelope))
            ).hexdigest()
            != envelope_digest
        ):
            raise ValueError("scientific record envelope digest mismatch")
    created = envelope["created_at"]
    if not isinstance(created, str) or not _UTC_RFC3339.fullmatch(created):
        raise ValueError("created_at must be UTC RFC3339")
    try:
        _utc_timestamp(datetime.fromisoformat(created.replace("Z", "+00:00")))
    except ValueError as error:
        raise ValueError("created_at must be UTC RFC3339") from error
    payload = envelope["payload"]
    if (
        payload.get("id") != envelope["record_id"]
        or payload.get("version") != envelope["record_version"]
    ):
        raise ValueError("envelope identity does not match payload")
    supersedes = envelope["supersedes_id"]
    if supersedes is not None and (
        not isinstance(supersedes, str) or not supersedes.strip()
    ):
        raise ValueError("invalid supersedes_id")
    decoded = {key: _decode_value(value) for key, value in payload.items()}
    return _decode_record(decoded, supersedes)
