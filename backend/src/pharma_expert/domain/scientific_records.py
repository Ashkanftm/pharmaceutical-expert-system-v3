"""Extensible contracts for versioned scientific records and resources.

These types validate shape and technical consistency; they do not establish
scientific validity or persist records.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import TypeAlias
from urllib.parse import urlsplit

_ID = re.compile(r"^[a-z][a-z0-9_]*:[A-Za-z0-9][A-Za-z0-9._~-]{0,127}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _identifier(value: str, name: str) -> None:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError(f"{name} must be a namespaced stable identifier")


class RecordKind(str, Enum):
    PROJECT = "project"
    MOLECULE = "molecule"
    SUBSTANCE = "substance"
    FORMULATION = "formulation"
    STUDY = "study"
    SAMPLE = "sample"
    EXPERIMENT = "experiment"
    RESOURCE = "resource"
    OBSERVATION = "observation"
    DERIVED = "derived"


class RecordNature(str, Enum):
    MEASURED = "measured"
    OBSERVED = "observed"
    PREDICTION = "prediction"
    MODEL_OUTPUT = "model_output"
    CALCULATION = "calculation"
    EXPERT_JUDGMENT = "expert_judgment"
    RESOURCE = "resource"


class MissingReason(str, Enum):
    UNKNOWN = "unknown"
    NOT_MEASURED = "not_measured"
    NOT_APPLICABLE = "not_applicable"
    BELOW_QUANTIFICATION_LIMIT = "below_quantification_limit"
    ABOVE_QUANTIFICATION_LIMIT = "above_quantification_limit"
    BELOW_DETECTION_LIMIT = "below_detection_limit"
    ABOVE_DETECTION_LIMIT = "above_detection_limit"
    WITHHELD = "withheld"
    INVALID = "invalid"


@dataclass(frozen=True, slots=True)
class MissingValue:
    reason: MissingReason
    limit: Decimal | None = None
    limit_unit: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.reason, MissingReason):
            raise ValueError("reason must be a MissingReason value")
        censored = self.reason in {
            MissingReason.BELOW_QUANTIFICATION_LIMIT,
            MissingReason.ABOVE_QUANTIFICATION_LIMIT,
            MissingReason.BELOW_DETECTION_LIMIT,
            MissingReason.ABOVE_DETECTION_LIMIT,
        }
        if censored != (self.limit is not None and self.limit_unit is not None):
            raise ValueError("censored values require both a limit and UCUM unit")
        if self.limit is not None and (
            not isinstance(self.limit, Decimal)
            or not self.limit.is_finite()
            or self.limit < 0
        ):
            raise ValueError("limit must be a finite non-negative Decimal")
        if self.limit_unit is not None:
            _unit(self.limit_unit)


Missing: TypeAlias = MissingValue


@dataclass(frozen=True, slots=True)
class Quantity:
    value: Decimal
    unit: str
    dimension: str
    original_value: Decimal | None = None
    original_unit: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.value, Decimal) or not self.value.is_finite():
            raise ValueError("value must be a finite Decimal")
        if self.original_value is not None and (
            not isinstance(self.original_value, Decimal)
            or not self.original_value.is_finite()
        ):
            raise ValueError("original_value must be a finite Decimal")
        if (self.original_value is None) != (self.original_unit is None):
            raise ValueError("original value and unit must be provided together")
        _unit(self.unit)
        if not self.dimension.strip():
            raise ValueError("dimension must not be blank")
        if _unit_dimension(self.unit) != self.dimension:
            if self.dimension not in {
                "dimensionless",
                "time",
                "mass",
                "volume",
                "amount_of_substance",
                "temperature",
                "pressure",
                "frequency",
                "length",
                "discipline_specific",
            } and not self.dimension.endswith("_per_time"):
                raise ValueError("dimension must be a supported dimension")
            raise ValueError("unit is incompatible with declared dimension")
        if self.original_unit is not None:
            _unit(self.original_unit)
            if _unit_dimension(self.original_unit) != self.dimension:
                raise ValueError(
                    "original unit is incompatible with declared dimension"
                )


def _unit(code: str) -> None:
    # Deliberately bounded UCUM-compatible code subset; extend as disciplines need it.
    if not isinstance(code, str) or not re.fullmatch(
        r"(?:1|%|[A-Za-z][A-Za-z0-9]*(?:/[A-Za-z][A-Za-z0-9]*)?|\[[^\]\[]+\])", code
    ):
        raise ValueError("unit must be a supported UCUM-compatible code")


def _validate_source_uri(uri: str) -> None:
    """Allow credential-free HTTP(S) and absolute URNs as source references."""
    if uri != uri.strip() or any(character.isspace() for character in uri):
        raise ValueError("source URI must not contain whitespace")
    parsed = urlsplit(uri)
    if parsed.scheme in {"http", "https"}:
        try:
            valid = (
                parsed.hostname is not None
                and (parsed.port is None or 1 <= parsed.port <= 65535)
                and parsed.username is None
                and parsed.password is None
            )
        except ValueError:
            valid = False
        if valid:
            return
        raise ValueError("source URI must be a valid HTTP(S) URI without credentials")
    if parsed.scheme == "urn" and parsed.path:
        return
    raise ValueError("source URI must use HTTP(S) or an absolute URN")


def _unit_dimension(code: str) -> str:
    if (
        code
        not in {
            "1",
            "%",
            "s",
            "h",
            "d",
            "kg",
            "g",
            "mg",
            "ug",
            "ng",
            "L",
            "mL",
            "uL",
            "mol",
            "mmol",
            "umol",
            "nmol",
            "K",
            "Cel",
            "Pa",
            "Hz",
            "m",
        }
        and "/" not in code
        and not code.startswith("[")
    ):
        raise ValueError("unit must be a supported UCUM-compatible code")
    if code in {"1", "%"}:
        return "dimensionless"
    if code in {"s", "h", "d"}:
        return "time"
    if code in {"kg", "g", "mg", "ug", "ng"}:
        return "mass"
    if code in {"L", "mL", "uL"}:
        return "volume"
    if code in {"mol", "mmol", "umol", "nmol"}:
        return "amount_of_substance"
    if code in {"K", "Cel"}:
        return "temperature"
    if code == "Pa":
        return "pressure"
    if code == "Hz":
        return "frequency"
    if code == "m":
        return "length"
    if "/" in code:
        numerator, denominator = code.split("/", 1)
        return f"{_unit_dimension(numerator)}_per_{_unit_dimension(denominator)}"
    if code.startswith("["):
        return "discipline_specific"
    return "unclassified"


@dataclass(frozen=True, slots=True)
class SourceMetadata:
    namespace: str
    external_id: str
    version: str
    title: str
    uri: str | None = None
    content_sha256: str | None = None

    def __post_init__(self) -> None:
        for name in ("namespace", "external_id", "version", "title"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must not be blank")
        if self.uri is not None and (
            not isinstance(self.uri, str) or not self.uri.strip()
        ):
            raise ValueError("uri must be nonblank when provided")
        if self.uri is not None:
            _validate_source_uri(self.uri)
        if self.content_sha256 is not None and (
            not isinstance(self.content_sha256, str)
            or not _SHA256.fullmatch(self.content_sha256)
        ):
            raise ValueError("content_sha256 must be lowercase SHA-256 hex")


@dataclass(frozen=True, slots=True)
class ProvenanceLink:
    record_id: str
    role: str
    input_sha256: str | None = None

    def __post_init__(self) -> None:
        _identifier(self.record_id, "provenance record_id")
        if not isinstance(self.role, str) or not self.role.strip():
            raise ValueError("provenance role must not be blank")
        if self.input_sha256 is not None and (
            not isinstance(self.input_sha256, str)
            or not _SHA256.fullmatch(self.input_sha256)
        ):
            raise ValueError("input_sha256 must be lowercase SHA-256 hex")


@dataclass(frozen=True, slots=True)
class QualityFlag:
    code: str
    severity: str
    detail: str

    def __post_init__(self) -> None:
        if not isinstance(self.code, str) or not re.fullmatch(
            r"[a-z][a-z0-9_]{1,63}", self.code
        ):
            raise ValueError("quality flag code must be machine-readable snake_case")
        if not isinstance(self.severity, str) or self.severity not in {
            "info",
            "warning",
            "error",
        }:
            raise ValueError("quality flag severity must be info, warning, or error")
        if not isinstance(self.detail, str) or not self.detail.strip():
            raise ValueError("quality flag detail must not be blank")


Value: TypeAlias = Decimal | str | bool | Quantity | MissingValue


@dataclass(frozen=True, slots=True)
class ScientificRecord:
    id: str
    kind: RecordKind
    version: str
    nature: RecordNature
    source: SourceMetadata
    values: tuple[tuple[str, Value], ...] = ()
    provenance: tuple[ProvenanceLink, ...] = ()
    supersedes: str | None = None
    method_version: str | None = None
    parameters: tuple[tuple[str, str], ...] = ()
    assumptions: tuple[str, ...] = ()
    quality_flags: tuple[QualityFlag, ...] = ()
    source_kind: str = "dataset"
    acquired_at: str | None = None
    technical_locator: str | None = None
    calculation_method: str | None = None
    calculation_version: str | None = None
    expected_output_sha256: str | None = None
    transformation_id: str | None = None
    transformation_version: str | None = None

    def __post_init__(self) -> None:
        _identifier(self.id, "record id")
        if not isinstance(self.kind, RecordKind):
            raise ValueError("kind must be a RecordKind value")
        if not isinstance(self.nature, RecordNature):
            raise ValueError("nature must be a RecordNature value")
        if not isinstance(self.version, str) or not self.version.strip():
            raise ValueError("version must not be blank")
        if self.source_kind not in {
            "dataset",
            "publication",
            "guideline",
            "calculation",
            "model_output",
            "expert_judgment",
        }:
            raise ValueError("unsupported evidence source type")
        if self.acquired_at is not None:
            try:
                from datetime import datetime

                parsed = datetime.fromisoformat(self.acquired_at.replace("Z", "+00:00"))
            except (TypeError, ValueError) as error:
                raise ValueError("acquired_at must be an ISO-8601 timestamp") from error
            if parsed.tzinfo is None:
                raise ValueError("acquired_at must include a timezone")
            if not isinstance(self.acquired_at, str):
                raise ValueError("acquired_at must be an ISO-8601 timestamp")
            from datetime import UTC

            object.__setattr__(
                self,
                "acquired_at",
                parsed.astimezone(UTC)
                .isoformat(timespec="microseconds")
                .replace("+00:00", "Z"),
            )
        for name in (
            "technical_locator",
            "calculation_method",
            "calculation_version",
            "transformation_id",
            "transformation_version",
        ):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be nonblank when provided")
        if self.expected_output_sha256 is not None and (
            not isinstance(self.expected_output_sha256, str)
            or not _SHA256.fullmatch(self.expected_output_sha256)
        ):
            raise ValueError("expected output digest must be lowercase SHA-256 hex")
        if self.supersedes is not None:
            _identifier(self.supersedes, "supersedes")
            if self.supersedes == self.id:
                raise ValueError("a record cannot supersede itself")
        names = [name for name, _ in self.values]
        if any(not isinstance(name, str) or not name.strip() for name in names) or len(
            names
        ) != len(set(names)):
            raise ValueError("value names must be nonblank and unique")
        for _, value in self.values:
            if not isinstance(value, (Decimal, str, bool, Quantity, MissingValue)):
                raise ValueError("record value has an unsupported type")
            if isinstance(value, Decimal) and not value.is_finite():
                raise ValueError("numeric values must be finite")
        if len({(link.record_id, link.role) for link in self.provenance}) != len(
            self.provenance
        ):
            raise ValueError("provenance links must be unique")
        if any(
            not isinstance(item, str) or not item.strip() for item in self.assumptions
        ):
            raise ValueError("assumptions must be nonblank text")
        if len({key for key, _ in self.parameters}) != len(self.parameters):
            raise ValueError("parameter names must be unique")
        for key, value in self.parameters:
            if (
                not isinstance(key, str)
                or not key.strip()
                or not isinstance(value, str)
            ):
                raise ValueError("parameters require nonblank names and text values")
        if self.kind is RecordKind.DERIVED:
            if not self.provenance or not self.method_version:
                raise ValueError("derived records require inputs and method_version")
            _validate_provenance_metadata(self)
        if self.nature is RecordNature.CALCULATION and (
            not self.calculation_method or not self.calculation_version
        ):
            raise ValueError(
                "calculation records require calculation method and version"
            )
        for key, _ in self.parameters:
            if not key.strip():
                raise ValueError("parameter names must not be blank")

    def reconstruction_report(
        self, available_inputs: set[str], available_methods: set[tuple[str, str]]
    ) -> str:
        if self.kind is not RecordKind.DERIVED:
            return "not_applicable: record is not derived"
        missing = sorted(
            {link.record_id for link in self.provenance} - available_inputs
        )
        if missing:
            return "impossible: missing inputs " + ", ".join(missing)
        if (
            not self.calculation_method
            or not self.calculation_version
            or (self.calculation_method, self.calculation_version)
            not in available_methods
        ):
            return "impossible: method version unavailable"
        return "reconstructable: inputs and method version are available"


def _validate_provenance_metadata(record: ScientificRecord) -> None:
    if not record.calculation_method or not record.calculation_version:
        raise ValueError("derived records require calculation method and version")
    if (
        record.method_version
        != f"{record.calculation_method}:{record.calculation_version}"
    ):
        raise ValueError("derived method_version must match method ID and version")
    if not record.acquired_at or not record.technical_locator:
        raise ValueError(
            "derived records require retrieval timestamp and technical locator"
        )
    if not record.parameters or not record.assumptions:
        raise ValueError("derived records require parameters and assumptions")
    if any(link.role != "input" for link in record.provenance):
        raise ValueError("derived provenance links must identify input lineage")
    if any(link.input_sha256 is None for link in record.provenance):
        raise ValueError("derived input lineage requires immutable input digests")
    if (record.transformation_id is None) != (record.transformation_version is None):
        raise ValueError(
            "transformation identity and version must be provided together"
        )
    if (
        record.transformation_id is not None
        and record.method_version
        != f"{record.transformation_id}:{record.transformation_version}"
    ):
        raise ValueError("transformation identity/version must match method_version")


ReconstructionMethod = Callable[
    [tuple[ScientificRecord, ...], tuple[tuple[str, str], ...], tuple[str, ...]],
    tuple[tuple[str, Value], ...],
]


@dataclass(frozen=True, slots=True)
class ReconstructionResult:
    status: str
    output_sha256: str | None = None
    values: tuple[tuple[str, Value], ...] = ()
    message: str = ""


class MethodRegistry:
    """Explicit registry of trusted deterministic methods; records never supply code."""

    def __init__(self) -> None:
        self._methods: dict[tuple[str, str], ReconstructionMethod] = {}

    def register(
        self, method_id: str, version: str, function: ReconstructionMethod
    ) -> None:
        key = (method_id, version)
        if not method_id.strip() or not version.strip() or key in self._methods:
            raise ValueError("method ID/version must be nonblank and unique")
        if not callable(function):
            raise ValueError("method implementation must be callable")
        self._methods[key] = function

    def reconstruct(
        self,
        record: ScientificRecord,
        inputs: dict[str, ScientificRecord],
        *,
        expected_output_sha256: str | None = None,
    ) -> ReconstructionResult:
        if record.kind is not RecordKind.DERIVED:
            return ReconstructionResult(
                "not_applicable", message="record is not derived"
            )
        try:
            _validate_provenance_metadata(record)
        except (AttributeError, TypeError, ValueError) as error:
            return ReconstructionResult("malformed_provenance", message=str(error))
        lineage = tuple(link.record_id for link in record.provenance)
        missing = tuple(sorted(set(lineage) - inputs.keys()))
        if missing:
            return ReconstructionResult("missing_inputs", message=", ".join(missing))
        if any(
            not isinstance(inputs[record_id], ScientificRecord) for record_id in lineage
        ):
            return ReconstructionResult(
                "malformed_inputs", message="input is not a ScientificRecord"
            )
        identity_mismatches = tuple(
            sorted(
                record_id for record_id in lineage if inputs[record_id].id != record_id
            )
        )
        if identity_mismatches:
            return ReconstructionResult(
                "input_identity_mismatch", message=", ".join(identity_mismatches)
            )
        changed = tuple(
            sorted(
                link.record_id
                for link in record.provenance
                if link.record_id in inputs
                and canonical_output_sha256(inputs[link.record_id].values)
                != link.input_sha256
            )
        )
        if changed:
            return ReconstructionResult("input_mismatch", message=", ".join(changed))
        if not record.calculation_method or not record.calculation_version:
            return ReconstructionResult(
                "malformed_provenance", message="calculation method/version missing"
            )
        method_key = (record.calculation_method, record.calculation_version)
        method = self._methods.get(method_key)
        if method is None:
            return ReconstructionResult(
                "unknown_method_version", message=f"{method_key[0]}:{method_key[1]}"
            )
        if record.method_version != f"{method_key[0]}:{method_key[1]}":
            return ReconstructionResult(
                "malformed_provenance", message="method identity/version mismatch"
            )
        try:
            values = method(
                tuple(inputs[item] for item in lineage),
                record.parameters,
                record.assumptions,
            )
            if not record.technical_locator or not record.technical_locator.strip():
                return ReconstructionResult(
                    "integrity_mismatch", message="provenance metadata changed"
                )
            output_hash = canonical_output_sha256(values)
            expected = (
                expected_output_sha256
                if expected_output_sha256 is not None
                else record.expected_output_sha256
            )
            if expected is not None and not _SHA256.fullmatch(expected):
                return ReconstructionResult(
                    "malformed_provenance",
                    message="expected output digest must be lowercase SHA-256 hex",
                )
            if expected is not None and output_hash != expected:
                return ReconstructionResult(
                    "digest_mismatch",
                    output_hash,
                    values,
                    "reconstructed output digest differs",
                )
            return ReconstructionResult("reconstructed", output_hash, values)
        except Exception as error:
            return ReconstructionResult("method_error", message=type(error).__name__)


def canonical_output_sha256(values: tuple[tuple[str, Value], ...]) -> str:
    encoded = json.dumps(
        _canonical(values), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _canonical(value: object) -> object:
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("non-finite value cannot be serialized")
        return {"type": "decimal", "value": str(value)}
    if isinstance(value, Quantity):
        return {
            "type": "quantity",
            "value": str(value.value),
            "unit": value.unit,
            "dimension": value.dimension,
            "original_value": str(value.original_value)
            if value.original_value is not None
            else None,
            "original_unit": value.original_unit,
        }
    if isinstance(value, MissingValue):
        return {
            "type": "missing",
            "reason": value.reason.value,
            "limit": str(value.limit) if value.limit is not None else None,
            "limit_unit": value.limit_unit,
        }
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, tuple):
        return [_canonical(item) for item in value]
    if isinstance(value, list):
        return [_canonical(item) for item in value]
    if isinstance(value, dict):
        return {key: _canonical(item) for key, item in value.items()}
    if isinstance(value, (str, bool, int)) or value is None:
        return value
    raise ValueError(f"unsupported canonical value: {type(value).__name__}")


class DuplicateClass(str, Enum):
    EXACT_CONTENT = "exact_content"
    EXACT_IDENTITY = "exact_identity"
    SAME_SOURCE_VERSION = "same_source_version"
    PROBABLE_SEMANTIC = "probable_semantic"
    DISTINCT_VERSION = "distinct_version"
    NO_MATCH = "no_match"


@dataclass(frozen=True, slots=True)
class DuplicateAssessment:
    classification: DuplicateClass
    review_required: bool
    reason: str = ""


def assess_duplicate(
    left: ScientificRecord,
    right: ScientificRecord,
    *,
    probable_semantic_match: bool = False,
) -> DuplicateAssessment:
    if left.id == right.id:
        if left == right:
            return DuplicateAssessment(
                DuplicateClass.EXACT_IDENTITY, False, "same record identity and content"
            )
        return DuplicateAssessment(
            DuplicateClass.EXACT_IDENTITY,
            True,
            "same record ID has conflicting content; human review required",
        )
    a, b = left.source, right.source
    if a.content_sha256 and a.content_sha256 == b.content_sha256:
        return DuplicateAssessment(DuplicateClass.EXACT_CONTENT, False)
    if (a.namespace, a.external_id, a.version) == (
        b.namespace,
        b.external_id,
        b.version,
    ):
        return DuplicateAssessment(DuplicateClass.SAME_SOURCE_VERSION, False)
    if (a.namespace, a.external_id) == (
        b.namespace,
        b.external_id,
    ) and a.version != b.version:
        return DuplicateAssessment(DuplicateClass.DISTINCT_VERSION, False)
    if probable_semantic_match:
        return DuplicateAssessment(
            DuplicateClass.PROBABLE_SEMANTIC,
            True,
            "caller indicated possible semantic similarity; no semantic algorithm is implemented",
        )
    return DuplicateAssessment(DuplicateClass.NO_MATCH, False)
