"""Professor execution kernel: explicit capability routing with fail-closed gates."""

import logging
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Protocol

from pharma_expert.application.task_acceptance import (
    AcceptanceCheckResult,
    AcceptanceCheckStatus,
    TaskAcceptanceStatus,
    evaluate_acceptance_checks,
)
from pharma_expert.application.task_planner import (
    TaskPlan,
    TaskPlanner,
    TaskPlanRequest,
    TaskReadiness,
)
from pharma_expert.domain.capabilities import (
    CapabilityDefinition,
    CapabilityRegistry,
    CapabilityState,
)

logger = logging.getLogger("pharma_expert.professor")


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


class TaskExecutionStatus(StrEnum):
    EXECUTED = "executed"
    FAILED = "failed"
    BLOCKED = "blocked"


class TaskPlanExecutionStatus(StrEnum):
    EXECUTED = "executed"
    PARTIAL = "partial"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class TaskExecutionItem:
    task_id: str
    status: TaskExecutionStatus
    response: ProfessorResponse | None
    error_code: str | None = None
    error_message: str | None = None
    acceptance_status: TaskAcceptanceStatus = TaskAcceptanceStatus.NOT_DEFINED
    acceptance_checks: tuple[AcceptanceCheckResult, ...] = ()
    acceptance_check_count: int = 0


@dataclass(frozen=True, slots=True)
class TaskPlanExecutionReport:
    request_id: str
    status: TaskPlanExecutionStatus
    items: tuple[TaskExecutionItem, ...]
    acceptance_checks_evaluated: bool = False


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

    def execute_plan(
        self,
        plan: TaskPlan,
        payloads: Mapping[str, Mapping[str, object]],
        data_class: ProfessorDataClass,
    ) -> TaskPlanExecutionReport:
        """Execute a validated DAG in order, preserving independent task progress."""
        if not isinstance(plan, TaskPlan):
            raise TypeError("plan must be a TaskPlan")
        if not isinstance(payloads, Mapping):
            raise TypeError("payloads must be a mapping")
        if not isinstance(data_class, ProfessorDataClass):
            raise TypeError("data_class must be a ProfessorDataClass")

        request = TaskPlanRequest(
            plan.request_id,
            plan.objective,
            tuple(item.task for item in plan.ordered_tasks),
        )
        canonical_plan = self.plan(request)
        if canonical_plan != plan:
            raise ValueError("task plan does not match the current Professor registry")

        ready_ids = {
            item.task.task_id
            for item in plan.ordered_tasks
            if item.readiness is TaskReadiness.READY
        }
        if set(payloads) != ready_ids:
            raise ValueError(
                "payloads must contain exactly one entry for each ready task"
            )
        if any(not isinstance(value, Mapping) for value in payloads.values()):
            raise TypeError("each task payload must be a mapping")

        dependency_satisfied: set[str] = set()
        completed_items: dict[str, TaskExecutionItem] = {}
        items: list[TaskExecutionItem] = []
        for planned in plan.ordered_tasks:
            task = planned.task
            if planned.readiness is TaskReadiness.BLOCKED:
                item = TaskExecutionItem(
                    task.task_id,
                    TaskExecutionStatus.BLOCKED,
                    None,
                    "PLAN_BLOCKED",
                    "; ".join(planned.blocked_reasons),
                    (
                        TaskAcceptanceStatus.NOT_EVALUATED
                        if task.acceptance_checks
                        else TaskAcceptanceStatus.NOT_DEFINED
                    ),
                    (),
                    len(task.acceptance_checks),
                )
            elif any(
                dependency not in dependency_satisfied
                for dependency in task.depends_on
            ):
                failed_dependencies = tuple(
                    dependency
                    for dependency in task.depends_on
                    if dependency not in dependency_satisfied
                )
                prerequisite_not_accepted = any(
                    dependency in completed_items
                    and completed_items[dependency].status
                    is TaskExecutionStatus.EXECUTED
                    and completed_items[dependency].acceptance_status
                    in {
                        TaskAcceptanceStatus.FAILED,
                        TaskAcceptanceStatus.NOT_EVALUABLE,
                    }
                    for dependency in failed_dependencies
                )
                item = TaskExecutionItem(
                    task.task_id,
                    TaskExecutionStatus.BLOCKED,
                    None,
                    (
                        "DEPENDENCY_NOT_ACCEPTED"
                        if prerequisite_not_accepted
                        else "DEPENDENCY_NOT_EXECUTED"
                    ),
                    (
                        "One or more prerequisite tasks executed but did not pass "
                        "their acceptance checks."
                        if prerequisite_not_accepted
                        else "One or more prerequisite tasks did not execute successfully."
                    ),
                    (
                        TaskAcceptanceStatus.NOT_EVALUATED
                        if task.acceptance_checks
                        else TaskAcceptanceStatus.NOT_DEFINED
                    ),
                    (),
                    len(task.acceptance_checks),
                )
            else:
                try:
                    response = self.execute(
                        ProfessorCommand(
                            f"{plan.request_id}:{task.task_id}",
                            task.capability_id,
                            task.operation,
                            payloads[task.task_id],
                            data_class,
                        )
                    )
                    check_results = evaluate_acceptance_checks(
                        task.acceptance_checks, response.result
                    )
                    if not check_results:
                        acceptance_status = TaskAcceptanceStatus.NOT_DEFINED
                    elif any(
                        check.status is AcceptanceCheckStatus.NOT_EVALUABLE
                        for check in check_results
                    ):
                        acceptance_status = TaskAcceptanceStatus.NOT_EVALUABLE
                    elif any(
                        check.status is AcceptanceCheckStatus.FAILED
                        for check in check_results
                    ):
                        acceptance_status = TaskAcceptanceStatus.FAILED
                    else:
                        acceptance_status = TaskAcceptanceStatus.PASSED
                    item = TaskExecutionItem(
                        task.task_id,
                        TaskExecutionStatus.EXECUTED,
                        response,
                        acceptance_status=acceptance_status,
                        acceptance_checks=check_results,
                        acceptance_check_count=len(task.acceptance_checks),
                    )
                    if acceptance_status in {
                        TaskAcceptanceStatus.NOT_DEFINED,
                        TaskAcceptanceStatus.PASSED,
                    }:
                        dependency_satisfied.add(task.task_id)
                except ProfessorExecutionError as error:
                    item = TaskExecutionItem(
                        task.task_id,
                        TaskExecutionStatus.FAILED,
                        None,
                        type(error).__name__,
                        str(error),
                        (
                            TaskAcceptanceStatus.NOT_EVALUATED
                            if task.acceptance_checks
                            else TaskAcceptanceStatus.NOT_DEFINED
                        ),
                        (),
                        len(task.acceptance_checks),
                    )
                except Exception:
                    logger.exception(
                        "Professor task handler failed",
                        extra={
                            "request_id": plan.request_id,
                            "task_id": task.task_id,
                            "capability_id": task.capability_id,
                        },
                    )
                    item = TaskExecutionItem(
                        task.task_id,
                        TaskExecutionStatus.FAILED,
                        None,
                        "HANDLER_FAILURE",
                        "The capability handler failed; inspect service logs.",
                        (
                            TaskAcceptanceStatus.NOT_EVALUATED
                            if task.acceptance_checks
                            else TaskAcceptanceStatus.NOT_DEFINED
                        ),
                        (),
                        len(task.acceptance_checks),
                    )
            items.append(item)
            completed_items[task.task_id] = item

        executed_count = sum(
            item.status is TaskExecutionStatus.EXECUTED for item in items
        )
        failed_count = sum(item.status is TaskExecutionStatus.FAILED for item in items)
        if executed_count == len(items):
            status = TaskPlanExecutionStatus.EXECUTED
        elif executed_count == 0 and failed_count == 0:
            status = TaskPlanExecutionStatus.BLOCKED
        elif failed_count == 0:
            status = TaskPlanExecutionStatus.PARTIAL
        elif executed_count == 0:
            status = TaskPlanExecutionStatus.FAILED
        else:
            status = TaskPlanExecutionStatus.PARTIAL
        checked_items = tuple(item for item in items if item.acceptance_check_count)
        acceptance_checks_evaluated = bool(checked_items) and all(
            item.acceptance_status
            in {TaskAcceptanceStatus.PASSED, TaskAcceptanceStatus.FAILED}
            for item in checked_items
        )
        return TaskPlanExecutionReport(
            plan.request_id, status, tuple(items), acceptance_checks_evaluated
        )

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
