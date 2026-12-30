"""JSON-compatible request adapter for assessment workflow use cases."""

from dataclasses import asdict, is_dataclass
from datetime import datetime
from enum import Enum
from typing import Any

from pharma_expert.application import AssessmentWorkflow
from pharma_expert.domain import (
    AssessmentOutcome,
    Evidence,
    EvidenceClaimRelationship,
    EvidenceConflict,
    EvidenceKind,
    EvidenceRelationshipType,
    EvidenceStatus,
    Provenance,
    UncertaintyLevel,
)


class RequestValidationError(ValueError):
    """A request payload cannot be converted to valid domain input."""


class AssessmentApi:
    def __init__(self, workflow: AssessmentWorkflow) -> None:
        self._workflow = workflow

    def list_evidence(self) -> list[dict[str, Any]]:
        return [_json_object(item) for item in self._workflow.list_evidence()]

    def create_evidence(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            provenance = self._mapping(payload, "provenance")
            item = Evidence(
                id=self._text(payload, "id"),
                kind=EvidenceKind(self._text(payload, "kind")),
                summary=self._text(payload, "summary"),
                provenance=Provenance(
                    source_title=self._text(provenance, "source_title"),
                    source_uri=self._text(provenance, "source_uri"),
                    retrieved_at=self._timestamp(provenance, "retrieved_at"),
                    locator=self._optional_text(provenance, "locator"),
                    source_version=self._optional_text(provenance, "source_version"),
                    source_digest=self._optional_text(provenance, "source_digest"),
                    processing_context=self._optional_text(
                        provenance, "processing_context"
                    ),
                ),
                recorded_at=self._timestamp(payload, "recorded_at"),
                status=EvidenceStatus(
                    payload.get("status", EvidenceStatus.CURRENT.value)
                ),
                supersedes_evidence_id=self._optional_text(
                    payload, "supersedes_evidence_id"
                ),
            )
            return _json_object(self._workflow.register_evidence(item))
        except (KeyError, TypeError, ValueError) as error:
            raise RequestValidationError(str(error)) from error

    def create_claim(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            claim_id = self._text(payload, "id")
            relationships = tuple(
                EvidenceClaimRelationship(
                    self._text(item, "evidence_id"),
                    claim_id,
                    EvidenceRelationshipType(self._text(item, "relationship")),
                    self._optional_text(item, "source_locator"),
                )
                for item in self._mapping_list(payload, "relationships", default=[])
            )
            if not relationships:
                raise ValueError(
                    "relationships must contain at least one evidence link"
                )
            claim = self._workflow.submit_claim(
                claim_id,
                self._text(payload, "statement"),
                relationships,
            )
            return _json_object(claim)
        except (KeyError, TypeError, ValueError) as error:
            raise RequestValidationError(str(error)) from error

    def create_assessment(
        self, claim_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        try:
            conflicts = tuple(
                EvidenceConflict(
                    self._pair(item, "evidence_ids"), self._text(item, "description")
                )
                for item in self._mapping_list(payload, "conflicts", default=[])
            )
            assessment = self._workflow.submit_assessment(
                claim_id,
                outcome=AssessmentOutcome(self._text(payload, "outcome")),
                uncertainty=UncertaintyLevel(self._text(payload, "uncertainty")),
                rationale=self._text(payload, "rationale"),
                assessed_evidence_ids=self._text_list(payload, "assessed_evidence_ids"),
                conflicts=conflicts,
            )
            return _json_object(assessment)
        except (KeyError, TypeError, ValueError) as error:
            raise RequestValidationError(str(error)) from error

    @staticmethod
    def _text(payload: dict[str, Any], key: str) -> str:
        value = payload[key]
        if not isinstance(value, str) or not value.strip():
            raise TypeError(f"{key} must be a non-blank string")
        return value

    @classmethod
    def _optional_text(cls, payload: dict[str, Any], key: str) -> str | None:
        return (
            None
            if key not in payload or payload[key] is None
            else cls._text(payload, key)
        )

    @staticmethod
    def _mapping(payload: dict[str, Any], key: str) -> dict[str, Any]:
        value = payload[key]
        if not isinstance(value, dict):
            raise TypeError(f"{key} must be an object")
        return value

    @classmethod
    def _text_list(cls, payload: dict[str, Any], key: str) -> tuple[str, ...]:
        value = payload[key]
        if not isinstance(value, list):
            raise TypeError(f"{key} must be an array")
        return tuple(cls._text({key: item}, key) for item in value)

    @classmethod
    def _pair(cls, payload: dict[str, Any], key: str) -> tuple[str, str]:
        values = cls._text_list(payload, key)
        if len(values) != 2:
            raise ValueError(f"{key} must contain exactly two ids")
        return values[0], values[1]

    @staticmethod
    def _mapping_list(
        payload: dict[str, Any], key: str, *, default: list[Any]
    ) -> list[dict[str, Any]]:
        value = payload.get(key, default)
        if not isinstance(value, list) or any(
            not isinstance(item, dict) for item in value
        ):
            raise TypeError(f"{key} must be an array of objects")
        return value

    @classmethod
    def _timestamp(cls, payload: dict[str, Any], key: str) -> datetime:
        value = cls._text(payload, key)
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise ValueError(f"{key} must be an ISO 8601 timestamp") from error
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(f"{key} must include a timezone")
        return parsed


JsonValue = str | int | float | bool | None | dict[str, "JsonValue"] | list["JsonValue"]


def _json_object(value: Any) -> dict[str, Any]:
    result = _json_value(value)
    if not isinstance(result, dict):
        raise TypeError("serialized record must be an object")
    return result


def _json_value(value: Any) -> JsonValue:
    if is_dataclass(value) and not isinstance(value, type):
        return _json_value(asdict(value))
    if isinstance(value, dict):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    if isinstance(value, Enum):
        return str(value.value)
    if isinstance(value, datetime):
        return value.isoformat()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError("value is not JSON-compatible")
