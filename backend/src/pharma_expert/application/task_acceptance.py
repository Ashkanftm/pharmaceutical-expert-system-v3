"""Deterministic evaluation of explicitly machine-readable task acceptance checks."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class AcceptanceCheckStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    NOT_EVALUABLE = "not_evaluable"


class TaskAcceptanceStatus(StrEnum):
    NOT_DEFINED = "not_defined"
    PASSED = "passed"
    FAILED = "failed"
    NOT_EVALUABLE = "not_evaluable"
    NOT_EVALUATED = "not_evaluated"


@dataclass(frozen=True, slots=True)
class AcceptanceCheckResult:
    expression: str
    status: AcceptanceCheckStatus
    rationale: str


_CHECK_PATTERN = re.compile(
    r"^json-pointer:(?P<pointer>(?:/(?:[^~/]|~[01])*)*)\s*==\s*(?P<expected>.+)$"
)


def _resolve_pointer(value: Any, pointer: str) -> tuple[bool, Any]:
    """Resolve an RFC 6901 JSON Pointer against JSON-compatible result data."""
    if pointer == "":
        return True, value
    if not pointer.startswith("/"):
        return False, None

    current = value
    for raw_token in pointer[1:].split("/"):
        token = raw_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, Mapping):
            if token not in current:
                return False, None
            current = current[token]
        elif isinstance(current, list):
            if token == "-" or not token.isdigit():
                return False, None
            if token != "0" and token.startswith("0"):
                return False, None
            index = int(token)
            if index >= len(current):
                return False, None
            current = current[index]
        else:
            return False, None
    return True, current


def _json_equal(actual: Any, expected: Any) -> bool:
    """Compare JSON values without Python's bool/int equality ambiguity."""
    if isinstance(actual, bool) or isinstance(expected, bool):
        return type(actual) is type(expected) and actual == expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return actual == expected
    return type(actual) is type(expected) and actual == expected


def evaluate_acceptance_check(expression: str, result: Any) -> AcceptanceCheckResult:
    """Evaluate one strict JSON-Pointer equality check; never execute free text.

    Supported form: json-pointer:/path/to/value == JSON-literal.
    An empty pointer addresses the entire result. Natural-language or malformed
    expressions remain NOT_EVALUABLE rather than being guessed or interpreted.
    """
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("acceptance check must be nonblank text")
    match = _CHECK_PATTERN.fullmatch(expression.strip())
    if match is None:
        return AcceptanceCheckResult(
            expression,
            AcceptanceCheckStatus.NOT_EVALUABLE,
            "Unsupported check syntax; use json-pointer:<pointer> == <JSON literal>.",
        )
    try:
        expected = json.loads(match.group("expected"))
    except (json.JSONDecodeError, TypeError):
        return AcceptanceCheckResult(
            expression,
            AcceptanceCheckStatus.NOT_EVALUABLE,
            "The expected value is not a valid JSON literal.",
        )

    pointer = match.group("pointer").rstrip()
    found, actual = _resolve_pointer(result, pointer)
    if not found:
        return AcceptanceCheckResult(
            expression,
            AcceptanceCheckStatus.FAILED,
            "The JSON Pointer does not resolve in the handler result.",
        )
    if _json_equal(actual, expected):
        return AcceptanceCheckResult(
            expression,
            AcceptanceCheckStatus.PASSED,
            "The resolved result value matches the expected JSON value.",
        )
    return AcceptanceCheckResult(
        expression,
        AcceptanceCheckStatus.FAILED,
        "The resolved result value does not match the expected JSON value.",
    )


def evaluate_acceptance_checks(
    expressions: tuple[str, ...], result: Any
) -> tuple[AcceptanceCheckResult, ...]:
    """Evaluate all checks independently and preserve their declared order."""
    if not isinstance(expressions, tuple):
        raise TypeError("acceptance checks must be a tuple")
    return tuple(evaluate_acceptance_check(item, result) for item in expressions)
