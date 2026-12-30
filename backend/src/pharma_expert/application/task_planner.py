"""Deterministic bounded task planning over registered Professor capabilities."""

import heapq
from dataclasses import dataclass
from enum import StrEnum

from pharma_expert.domain.capabilities import CapabilityRegistry, CapabilityState


class TaskReadiness(StrEnum):
    READY = "ready"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class TaskNode:
    task_id: str
    objective: str
    capability_id: str
    operation: str
    depends_on: tuple[str, ...]
    input_refs: tuple[str, ...]
    output_refs: tuple[str, ...]
    acceptance_checks: tuple[str, ...]
    stop_condition: str

    def __post_init__(self) -> None:
        for name in (
            "task_id",
            "objective",
            "capability_id",
            "operation",
            "stop_condition",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be nonblank text")
        for name in ("depends_on", "input_refs", "output_refs", "acceptance_checks"):
            values = getattr(self, name)
            if not isinstance(values, tuple):
                raise TypeError(f"{name} must be a tuple")
            if any(not isinstance(item, str) or not item.strip() for item in values):
                raise ValueError(f"{name} must contain nonblank values")
            if len(values) != len(set(values)):
                raise ValueError(f"{name} must not contain duplicates")
        if self.task_id in self.depends_on:
            raise ValueError("a task cannot depend on itself")


@dataclass(frozen=True, slots=True)
class TaskPlanRequest:
    request_id: str
    objective: str
    tasks: tuple[TaskNode, ...]

    def __post_init__(self) -> None:
        if not self.request_id.strip() or not self.objective.strip():
            raise ValueError("request_id and objective must be nonblank")
        if not isinstance(self.tasks, tuple) or not self.tasks:
            raise ValueError("tasks must be a nonempty tuple")
        if any(not isinstance(task, TaskNode) for task in self.tasks):
            raise TypeError("tasks must contain only TaskNode values")
        if len(self.tasks) > 100:
            raise ValueError("a plan may contain at most 100 tasks")
        ids = tuple(task.task_id for task in self.tasks)
        if len(ids) != len(set(ids)):
            raise ValueError("task IDs must be unique")


@dataclass(frozen=True, slots=True)
class PlannedTask:
    task: TaskNode
    readiness: TaskReadiness
    blocked_reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class TaskPlan:
    request_id: str
    objective: str
    ordered_tasks: tuple[PlannedTask, ...]
    status: str


class TaskPlanner:
    """Build a deterministic DAG plan; planning never executes a task."""

    def __init__(
        self,
        registry: CapabilityRegistry,
        executable_capability_ids: frozenset[str],
    ) -> None:
        self._registry = registry
        self._executable = executable_capability_ids

    def plan(self, request: TaskPlanRequest) -> TaskPlan:
        nodes = {task.task_id: task for task in request.tasks}
        dependents: dict[str, list[str]] = {task_id: [] for task_id in nodes}
        indegree = {task_id: 0 for task_id in nodes}
        for task in request.tasks:
            for dependency in task.depends_on:
                if dependency not in nodes:
                    raise ValueError(
                        f"task '{task.task_id}' references unknown dependency '{dependency}'"
                    )
                dependents[dependency].append(task.task_id)
                indegree[task.task_id] += 1

        ready = [task_id for task_id, degree in indegree.items() if degree == 0]
        heapq.heapify(ready)
        ordered_ids: list[str] = []
        while ready:
            task_id = heapq.heappop(ready)
            ordered_ids.append(task_id)
            for dependent in sorted(dependents[task_id]):
                indegree[dependent] -= 1
                if indegree[dependent] == 0:
                    heapq.heappush(ready, dependent)
        if len(ordered_ids) != len(nodes):
            raise ValueError("task dependencies contain a cycle")
        depth: dict[str, int] = {}
        for task_id in ordered_ids:
            depth[task_id] = 1 + max(
                (depth[item] for item in nodes[task_id].depends_on), default=0
            )
            if depth[task_id] > 20:
                raise ValueError("task dependency depth may not exceed 20")

        planned: dict[str, PlannedTask] = {}
        for task_id in ordered_ids:
            task = nodes[task_id]
            reasons: list[str] = []
            capability = self._registry.get(task.capability_id)
            if capability is None:
                reasons.append("capability is not registered")
            else:
                if task.operation not in capability.operations:
                    reasons.append("operation is not supported by the capability")
                if capability.state not in {
                    CapabilityState.AVAILABLE,
                    CapabilityState.PARTIAL,
                }:
                    reasons.append(f"capability is {capability.state.value}")
                if task.capability_id not in self._executable:
                    reasons.append("capability has no executable handler")
            if any(
                planned[dependency].readiness is TaskReadiness.BLOCKED
                for dependency in task.depends_on
            ):
                reasons.append("one or more prerequisite tasks are blocked")
            readiness = (
                TaskReadiness.BLOCKED if reasons else TaskReadiness.READY
            )
            planned[task_id] = PlannedTask(task, readiness, tuple(reasons))

        ordered = tuple(planned[task_id] for task_id in ordered_ids)
        ready_count = sum(item.readiness is TaskReadiness.READY for item in ordered)
        status = (
            "ready"
            if ready_count == len(ordered)
            else "blocked"
            if ready_count == 0
            else "partially_blocked"
        )
        return TaskPlan(request.request_id, request.objective, ordered, status)
