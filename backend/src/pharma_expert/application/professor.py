"""Professor execution kernel: explicit capability routing with fail-closed gates."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Protocol

from pharma_expert.application.task_planner import (
    TaskPlan,
    TaskPlanner,
    TaskPlanRequest,
)
from pharma_expert.domain.capabilities import (
    CapabilityDefinition,
    CapabilityRegistry,
    CapabilityState,
)


class ProfessorDataClass(StrEnum):
    """Caller-declared data class; it is not a patient-data classifier."""

    GENERAL_SCIENTIFIC = "general_scientific"
    SYNTHETIC = "synthetic"
    PATIENT = "patient"


class ProfessorExecutionError(Exception):
    """Base error for deterministic Professor execution failures."""


class CapabilityNotFoundError(ProfessorExecutionError):
    pass


class CapabilityNotExecutableError(ProfessorExecutionError):
    pass


class CapabilityOperationNotSupportedError(ProfessorExecutionError):
    pass


class ProtectedDataOperationDeniedError(ProfessorExecutionError):
    pass


@dataclass(frozen=True, slots=True)
class ProfessorCommand:
    command_id: str
    capability_id: str
    operation: str
    payload: Mapping[str, object]
    data_class: ProfessorDataClass

    def __post_init__(self) -> None:
        for name in ("command_id", "capability_id", "operation"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be nonblank text")
        if not isinstance(self.payload, Mapping):
            raise TypeError("payload must be a mapping")
        if any(not isinstance(key, str) or not key.strip() for key in self.payload):
            raise ValueError("payload keys must be nonblank strings")
        object.__setattr__(self, "payload", MappingProxyType(dict(self.payload)))
        if not isinstance(self.data_class, ProfessorDataClass):
            raise ValueError("data_class must be a ProfessorDataClass")


@dataclass(frozen=True, slots=True)
class ProfessorResponse:
    command_id: str
    capability_id: str
    capability_version: str
    status: str
    result: object
    limitations: tuple[str, ...]
    professional_review_required: bool


class CapabilityHandler(Protocol):
    def __call__(self, payload: Mapping[str, object]) -> object: ...


class Professor:
    """Execute only explicitly registered capabilities and declared operations."""

    def __init__(
        self,
        registry: CapabilityRegistry,
        handlers: Mapping[str, CapabilityHandler],
    ) -> None:
        self._registry = registry
        self._handlers = dict(handlers)
        declared = {item.capability_id for item in registry.list()}
        if any(key not in declared for key in self._handlers):
            raise ValueError("a handler cannot be registered for an unknown capability")
        self._planner = TaskPlanner(registry, frozenset(self._handlers))

    def plan(self, request: TaskPlanRequest) -> TaskPlan:
        """Create a bounded task DAG without executing any task."""
        return self._planner.plan(request)

    @property
    def capabilities(self) -> tuple[CapabilityDefinition, ...]:
        return self._registry.list()

    def execute(self, command: ProfessorCommand) -> ProfessorResponse:
        if not isinstance(command, ProfessorCommand):
            raise TypeError("command must be a ProfessorCommand")
        definition = self._registry.get(command.capability_id)
        if definition is None:
            raise CapabilityNotFoundError("requested capability is not registered")
        if command.operation not in definition.operations:
            raise CapabilityOperationNotSupportedError(
                "operation is not declared by the requested capability"
            )
        if definition.state not in {
            CapabilityState.AVAILABLE,
            CapabilityState.PARTIAL,
        }:
            raise CapabilityNotExecutableError(
                f"capability is {definition.state.value} and cannot execute"
            )
        if command.data_class is ProfessorDataClass.PATIENT and not (
            definition.accepts_patient_data
        ):
            raise ProtectedDataOperationDeniedError(
                "patient-specific processing is disabled for this capability"
            )
        if definition.clinical_output:
            raise ProtectedDataOperationDeniedError(
                "clinical output is disabled until technical safeguards and "
                "qualified-professional review are implemented and verified"
            )
        handler = self._handlers.get(definition.capability_id)
        if handler is None:
            raise CapabilityNotExecutableError("capability has no executable handler")
        result = handler(command.payload)
        return ProfessorResponse(
            command.command_id,
            definition.capability_id,
            definition.version,
            "completed",
            result,
            definition.limitations,
            definition.requires_professional_review,
        )
