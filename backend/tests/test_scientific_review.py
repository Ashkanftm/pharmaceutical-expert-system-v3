import json
import unittest
from decimal import Decimal

from fastapi.testclient import TestClient

from pharma_expert.api.app import create_app
from pharma_expert.application.authorization import (
    AuthorizationDecision,
    AuthorizationOutcome,
    AuthorizationRequest,
)
from pharma_expert.composition import compose_local_assessment
from pharma_expert.domain import (
    MissingReason,
    MissingValue,
    QualityFlag,
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    encode_scientific_record,
)


class _PermitAllTestAuthorization:
    def authorize(self, request: AuthorizationRequest) -> AuthorizationDecision:
        return AuthorizationDecision(
            f"test-permit:{request.request_id}",
            AuthorizationOutcome.PERMIT,
            "TEST_AUTHORIZATION_PERMIT",
            "Test-only authorization permit.",
            "test-policy-v1",
        )


def _authorized_app():
    return create_app(
        compose_local_assessment(None),
        authorization_port=_PermitAllTestAuthorization(),
    )


class ScientificReviewTests(unittest.TestCase):
    def test_scientific_record_review_api_is_default_deny(self):
        record = ScientificRecord(
            "experiment:default-deny",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "default-deny", "1", "Fixture"),
            values=(("mass", Decimal("1")),),
        )
        response = TestClient(create_app(compose_local_assessment(None))).post(
            "/api/v1/scientific-records/review",
            json={
                "record": json.loads(encode_scientific_record(record)),
                "required_inputs": ["mass"],
            },
        )
        self.assertEqual(response.status_code, 403)

    def test_api_reports_missingness_provenance_and_flags(self):
        record = ScientificRecord(
            "experiment:api",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "api-fixture", "1", "Fixture"),
            values=(
                ("mass", Decimal("1")),
                ("purity", MissingValue(MissingReason.NOT_MEASURED)),
            ),
            quality_flags=(QualityFlag("uncertain", "warning", "Synthetic flag"),),
        )
        payload = json.loads(encode_scientific_record(record))
        response = TestClient(_authorized_app()).post(
            "/api/v1/scientific-records/review",
            json={
                "record": payload,
                "required_inputs": ["mass", "purity", "temperature"],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["missing_inputs"], ["purity", "temperature"])
        self.assertEqual(response.json()["source"]["version"], "1")
        self.assertEqual(response.json()["quality_flags"][0]["code"], "uncertain")

    def test_api_marks_censored_required_measurement_as_incomplete(self):
        record = ScientificRecord(
            "experiment:censored",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "censored-fixture", "1", "Fixture"),
            values=(
                (
                    "concentration",
                    MissingValue(
                        MissingReason.BELOW_QUANTIFICATION_LIMIT,
                        Decimal("0.1"),
                        "mg/L",
                    ),
                ),
            ),
        )
        response = TestClient(_authorized_app()).post(
            "/api/v1/scientific-records/review",
            json={
                "record": json.loads(encode_scientific_record(record)),
                "required_inputs": ["concentration"],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["complete"])
        self.assertEqual(response.json()["missing_inputs"], ["concentration"])

    def test_api_rejects_duplicate_required_inputs(self):
        record = ScientificRecord(
            "experiment:duplicate",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "duplicate-fixture", "1", "Fixture"),
        )
        response = TestClient(_authorized_app()).post(
            "/api/v1/scientific-records/review",
            json={
                "record": json.loads(encode_scientific_record(record)),
                "required_inputs": ["mass", "mass"],
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_api_rejects_non_string_required_input_without_internal_error(self):
        record = ScientificRecord(
            "experiment:bad-required",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "bad-required", "1", "Fixture"),
        )
        response = TestClient(_authorized_app()).post(
            "/api/v1/scientific-records/review",
            json={
                "record": json.loads(encode_scientific_record(record)),
                "required_inputs": [None],
            },
        )
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["error"]["code"], "invalid_request")

    def test_invalid_record_fails_safely(self):
        client = TestClient(_authorized_app())
        response = client.post(
            "/api/v1/scientific-records/review",
            json={"record": {}, "required_inputs": ["mass"]},
        )
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("traceback", response.text.lower())

    def test_unknown_field_and_invalid_provenance_are_rejected(self):
        record = ScientificRecord(
            "experiment:one",
            RecordKind.EXPERIMENT,
            "1",
            RecordNature.MEASURED,
            SourceMetadata("synthetic", "one", "1", "Example"),
        )
        payload = json.loads(encode_scientific_record(record))
        client = TestClient(_authorized_app())
        payload["acquired_at"] = "not-a-time"
        self.assertEqual(
            client.post(
                "/api/v1/scientific-records/review",
                json={"record": payload, "required_inputs": []},
            ).status_code,
            400,
        )
