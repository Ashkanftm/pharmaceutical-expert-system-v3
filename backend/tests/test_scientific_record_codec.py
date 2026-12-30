import hashlib
import json
import unittest
from datetime import UTC, datetime
from decimal import Decimal

from pharma_expert.domain import (
    MissingReason,
    MissingValue,
    ProvenanceLink,
    Quantity,
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
)
from pharma_expert.infrastructure.scientific_record_codec import (
    canonical_json_bytes,
    decode_legacy_v0_scientific_record,
    decode_scientific_record,
    encode_scientific_record,
)


def sample_record() -> ScientificRecord:
    return ScientificRecord(
        "derived:sample",
        RecordKind.DERIVED,
        "2",
        RecordNature.CALCULATION,
        SourceMetadata("synthetic", "fixture", "1", "Fixture"),
        values=(
            ("amount", Quantity(Decimal("1.20"), "mg", "mass", Decimal("1200"), "ug")),
            (
                "missing",
                MissingValue(MissingReason.BELOW_DETECTION_LIMIT, Decimal("0.1"), "mg"),
            ),
        ),
        provenance=(ProvenanceLink("observation:input", "input", "a" * 64),),
        supersedes="derived:old",
        method_version="mean:1",
        parameters=(("scale", "1"),),
        assumptions=("synthetic",),
        source_kind="calculation",
        acquired_at="2026-01-01T03:30:00+03:30",
        technical_locator="fixture:sample",
        calculation_method="mean",
        calculation_version="1",
        transformation_id="mean",
        transformation_version="1",
    )


class ScientificRecordCodecTests(unittest.TestCase):
    def test_deterministic_payload_digest_round_trip_and_envelope_metadata(self):
        instant = datetime(2026, 12, 2, 1, 2, 3, tzinfo=UTC)
        encoded = encode_scientific_record(sample_record(), created_at=instant)
        self.assertEqual(
            encoded, encode_scientific_record(sample_record(), created_at=instant)
        )
        envelope = json.loads(encoded)
        self.assertEqual(envelope["schema_name"], "pharma-expert.scientific-record")
        self.assertEqual(envelope["schema_version"], 2)
        self.assertEqual(envelope["created_at"], "2026-12-02T01:02:03.000000Z")
        self.assertEqual(envelope["supersedes_id"], "derived:old")
        self.assertEqual(
            envelope["payload_sha256"],
            hashlib.sha256(canonical_json_bytes(envelope["payload"])).hexdigest(),
        )
        envelope_metadata = {
            "created_at": envelope["created_at"],
            "supersedes_id": envelope["supersedes_id"],
        }
        self.assertEqual(
            envelope["envelope_sha256"],
            hashlib.sha256(canonical_json_bytes(envelope_metadata)).hexdigest(),
        )
        restored = decode_scientific_record(encoded)
        self.assertEqual(restored, sample_record())
        self.assertEqual(restored.values[0][1].value, Decimal("1.20"))

    def test_digest_tampering_and_unknown_schema_or_fields_fail_closed(self):
        envelope = json.loads(encode_scientific_record(sample_record()))
        tampered = dict(envelope)
        tampered["payload_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            decode_scientific_record(json.dumps(tampered))
        for key, value in (("schema_version", 3), ("unexpected", True)):
            bad = dict(envelope)
            bad[key] = value
            with self.assertRaises(ValueError):
                decode_scientific_record(json.dumps(bad))
        payload = dict(envelope["payload"], unexpected=True)
        bad = dict(envelope, payload=payload)
        with self.assertRaisesRegex(ValueError, "payload fields"):
            decode_scientific_record(json.dumps(bad))

    def test_envelope_metadata_tampering_fails_closed(self):
        encoded = encode_scientific_record(
            sample_record(), created_at=datetime(2026, 12, 2, 1, 2, 3, tzinfo=UTC)
        )
        for key, value in (
            ("created_at", "2026-12-03T01:02:03Z"),
            ("supersedes_id", "derived:substituted"),
        ):
            envelope = json.loads(encoded)
            envelope[key] = value
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(ValueError, "envelope digest mismatch"),
            ):
                decode_scientific_record(json.dumps(envelope))

    def test_unknown_tag_and_tag_fields_are_rejected(self):
        envelope = json.loads(encode_scientific_record(sample_record()))
        payload = envelope["payload"]
        payload["values"][0][1]["__type__"] = "future"
        envelope["payload_sha256"] = hashlib.sha256(
            canonical_json_bytes(payload)
        ).hexdigest()
        with self.assertRaisesRegex(ValueError, "unknown tagged"):
            decode_scientific_record(json.dumps(envelope))

    def test_decoder_rejects_non_rfc3339_or_non_utc_creation_times(self):
        encoded = encode_scientific_record(
            sample_record(), created_at=datetime(2026, 12, 2, 1, 2, 3, tzinfo=UTC)
        )
        for created_at in (
            "2026-12-02T01:02Z",
            "2026-12-02T01:02:03+00:00:00",
            "2026-12-02T01:02:03+03:30",
            "2026-13-02T01:02:03Z",
        ):
            envelope = json.loads(encoded)
            envelope["created_at"] = created_at
            envelope["envelope_sha256"] = hashlib.sha256(
                canonical_json_bytes(
                    {
                        "created_at": envelope["created_at"],
                        "supersedes_id": envelope["supersedes_id"],
                    }
                )
            ).hexdigest()
            with (
                self.subTest(created_at=created_at),
                self.assertRaisesRegex(ValueError, "created_at must be UTC RFC3339"),
            ):
                decode_scientific_record(json.dumps(envelope))

    def test_decoder_rejects_duplicate_json_keys(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON object key"):
            decode_scientific_record(
                '{"schema_name":"pharma-expert.scientific-record",'
                '"schema_name":"pharma-expert.scientific-record"}'
            )

    def test_legacy_flat_v0_and_versioned_envelope_v1_remain_readable(self):
        payload = {
            "id": "experiment:legacy",
            "kind": "experiment",
            "version": "1",
            "nature": "measured",
            "source": {
                "namespace": "synthetic",
                "external_id": "legacy",
                "version": "1",
                "title": "Legacy",
                "uri": None,
                "content_sha256": None,
            },
            "values": [],
            "provenance": [],
            "supersedes": None,
            "method_version": None,
            "parameters": [],
            "assumptions": [],
            "quality_flags": [],
        }
        serialized = json.dumps(payload)
        self.assertEqual(
            decode_legacy_v0_scientific_record(serialized).id, "experiment:legacy"
        )
        self.assertEqual(decode_scientific_record(serialized).id, "experiment:legacy")
        envelope_v1 = json.loads(encode_scientific_record(sample_record()))
        envelope_v1["schema_version"] = 1
        envelope_v1.pop("envelope_sha256")
        self.assertEqual(
            decode_scientific_record(json.dumps(envelope_v1)), sample_record()
        )
        payload["schema_version"] = 9
        with self.assertRaisesRegex(ValueError, "legacy flat"):
            decode_legacy_v0_scientific_record(json.dumps(payload))
        with self.assertRaises(ValueError):
            decode_scientific_record(json.dumps(payload))


if __name__ == "__main__":
    unittest.main()
