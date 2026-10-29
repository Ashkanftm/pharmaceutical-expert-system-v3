"""Boundary for future AI orchestration; no model behavior is defined here."""

from typing import Protocol


class AssessmentOrchestrator(Protocol):
    def prepare_assessment(self, request: object) -> object: ...
