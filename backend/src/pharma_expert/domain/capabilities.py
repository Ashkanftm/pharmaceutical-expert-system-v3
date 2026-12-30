"""Versioned descriptions of executable and gated Professor capabilities."""

from dataclasses import dataclass
from enum import StrEnum


class CapabilityState(StrEnum):
    AVAILABLE = "available"
    PARTIAL = "partial"
    GATED = "gated"
    PLANNED = "planned"


@dataclass(frozen=True, slots=True)
class CapabilityDefinition:
    """A capability contract; declaration alone never makes it executable."""

    capability_id: str
    version: str
    title: str
    description: str
    state: CapabilityState
    operations: tuple[str, ...]
    catalog_refs: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()
    requires_professional_review: bool = False
    accepts_patient_data: bool = False
    clinical_output: bool = False

    def __post_init__(self) -> None:
        for name in ("capability_id", "version", "title", "description"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be nonblank text")
        if not isinstance(self.state, CapabilityState):
            raise ValueError("state must be a CapabilityState")
        if not self.operations or any(
            not isinstance(item, str) or not item.strip() for item in self.operations
        ):
            raise ValueError("operations must contain nonblank values")
        if len(self.operations) != len(set(self.operations)):
            raise ValueError("operations must be unique")
        if any(
            not isinstance(item, str) or not item.strip() for item in self.catalog_refs
        ):
            raise ValueError("catalog_refs must contain nonblank values")
        if len(self.catalog_refs) != len(set(self.catalog_refs)):
            raise ValueError("catalog_refs must be unique")
        if any(
            not isinstance(item, str) or not item.strip() for item in self.limitations
        ):
            raise ValueError("limitations must contain nonblank values")
        if len(self.limitations) != len(set(self.limitations)):
            raise ValueError("limitations must be unique")
        if any(
            not isinstance(value, bool)
            for value in (
                self.requires_professional_review,
                self.accepts_patient_data,
                self.clinical_output,
            )
        ):
            raise ValueError("capability safety flags must be booleans")
        if self.clinical_output and not self.requires_professional_review:
            raise ValueError(
                "clinical output capabilities must require professional review"
            )
        if self.accepts_patient_data and not self.requires_professional_review:
            raise ValueError(
                "patient-data capabilities must require professional review"
            )


class CapabilityRegistry:
    """Immutable, deterministic capability inventory."""

    def __init__(self, definitions: tuple[CapabilityDefinition, ...]) -> None:
        if not isinstance(definitions, tuple) or any(
            not isinstance(item, CapabilityDefinition) for item in definitions
        ):
            raise TypeError("definitions must be a tuple of CapabilityDefinition")
        ids = tuple(item.capability_id for item in definitions)
        if len(ids) != len(set(ids)):
            raise ValueError(
                "a runtime registry snapshot must contain one active version per capability"
            )
        self._definitions = tuple(
            sorted(definitions, key=lambda item: (item.capability_id, item.version))
        )

    def list(self) -> tuple[CapabilityDefinition, ...]:
        return self._definitions

    def get(self, capability_id: str) -> CapabilityDefinition | None:
        return next(
            (item for item in self._definitions if item.capability_id == capability_id),
            None,
        )
