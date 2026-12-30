"""Bounded completeness review of a structured scientific record."""

from typing import Any

from pharma_expert.domain import MissingValue, ScientificRecord


def review_scientific_record(
    record: ScientificRecord, required: list[str]
) -> dict[str, Any]:
    if any(not isinstance(name, str) or not name.strip() for name in required):
        raise ValueError("required input names must be nonblank and unique")
    if len(required) != len(set(required)):
        raise ValueError("required input names must be nonblank and unique")
    values = dict(record.values)
    missing = [
        name
        for name in required
        if name not in values or isinstance(values[name], MissingValue)
    ]
    return {
        "record_id": record.id,
        "required_inputs": required,
        "missing_inputs": missing,
        "complete": not missing,
        "source": {
            "namespace": record.source.namespace,
            "external_id": record.source.external_id,
            "version": record.source.version,
        },
        "quality_flags": [
            {"code": flag.code, "severity": flag.severity, "detail": flag.detail}
            for flag in record.quality_flags
        ],
        "limitation": "Structural completeness does not establish scientific validity.",
    }
