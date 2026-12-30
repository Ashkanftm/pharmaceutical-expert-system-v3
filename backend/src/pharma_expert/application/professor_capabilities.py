"""Concrete, bounded capability handlers wired into the Professor runtime."""

from collections.abc import Mapping

from pharma_expert.application.scientific_review import review_scientific_record
from pharma_expert.domain import ScientificRecord


def review_record_capability(payload: Mapping[str, object]) -> object:
    """Review structural completeness only; never infer scientific validity."""
    record = payload.get("record")
    required = payload.get("required_inputs")
    if not isinstance(record, ScientificRecord):
        raise TypeError("record must be a decoded ScientificRecord")
    if not isinstance(required, (tuple, list)) or any(
        not isinstance(item, str) for item in required
    ):
        raise TypeError("required_inputs must be a sequence of strings")
    return review_scientific_record(record, list(required))
