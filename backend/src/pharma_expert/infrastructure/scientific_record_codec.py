"""Shared typed JSON representation for scientific records."""

import json
from datetime import datetime
from decimal import Decimal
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


def encode_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return {"__type__": "decimal", "value": str(value)}
    if isinstance(value, Quantity):
        return {"__type__": "quantity", "value": str(value.value), "unit": value.unit, "dimension": value.dimension, "original_value": str(value.original_value) if value.original_value is not None else None, "original_unit": value.original_unit}
    if isinstance(value, MissingValue):
        return {"__type__": "missing", "reason": value.reason.value, "limit": str(value.limit) if value.limit is not None else None, "limit_unit": value.limit_unit}
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "value"):
        return value.value
    if isinstance(value, (tuple, list)):
        return [encode_value(item) for item in value]
    if isinstance(value, dict):
        return {key: encode_value(item) for key, item in value.items()}
    if hasattr(value, "__dataclass_fields__"):
        return {name: encode_value(getattr(value, name)) for name in value.__dataclass_fields__}
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise ValueError(f"unsupported canonical value: {type(value).__name__}")


def encode_scientific_record(record: ScientificRecord) -> str:
    return json.dumps(encode_value(record), sort_keys=True, separators=(",", ":"))


def decode_scientific_record(payload: str) -> ScientificRecord:
    data = json.loads(payload)
    allowed = set(ScientificRecord.__dataclass_fields__)
    if not isinstance(data, dict) or set(data) - allowed:
        raise ValueError("unknown scientific record fields")

    def decode(value: Any) -> Any:
        if isinstance(value, dict) and "__type__" in value:
            kind = value["__type__"]
            if kind == "decimal":
                return Decimal(value["value"])
            if kind == "quantity":
                return Quantity(Decimal(value["value"]), value["unit"], value["dimension"], Decimal(value["original_value"]) if value["original_value"] is not None else None, value["original_unit"])
            if kind == "missing":
                return MissingValue(MissingReason(value["reason"]), Decimal(value["limit"]) if value["limit"] is not None else None, value["limit_unit"])
        return value

    return ScientificRecord(
        data["id"], RecordKind(data["kind"]), data["version"], RecordNature(data["nature"]),
        SourceMetadata(**data["source"]), tuple((key, decode(value)) for key, value in data["values"]),
        tuple(ProvenanceLink(**item) for item in data["provenance"]), data["supersedes"],
        data["method_version"], tuple(tuple(item) for item in data["parameters"]),
        tuple(data["assumptions"]), tuple(QualityFlag(**item) for item in data["quality_flags"]),
        source_kind=data.get("source_kind", "dataset"),
        acquired_at=data.get("acquired_at"),
        technical_locator=data.get("technical_locator"),
        calculation_method=data.get("calculation_method"),
        calculation_version=data.get("calculation_version"),
        expected_output_sha256=data.get("expected_output_sha256"),
        transformation_id=data.get("transformation_id"),
        transformation_version=data.get("transformation_version"),
    )
