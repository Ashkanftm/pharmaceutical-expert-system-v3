import unittest
from decimal import Decimal

from pharma_expert.domain import (
    DuplicateClass,
    MethodRegistry,
    MissingReason,
    MissingValue,
    ProvenanceLink,
    QualityFlag,
    Quantity,
    RecordKind,
    RecordNature,
    ScientificRecord,
    SourceMetadata,
    assess_duplicate,
    canonical_output_sha256,
)


def source(
    external_id: str = "id-1", version: str = "1", digest: str | None = None
) -> SourceMetadata:
    return SourceMetadata(
        "pubmed", external_id, version, "Synthetic reference", content_sha256=digest
    )


def record(
    identifier: str = "experiment:one",
    src: SourceMetadata | None = None,
    **kwargs: object,
) -> ScientificRecord:
    return ScientificRecord(
        identifier,
        RecordKind.EXPERIMENT,
        "1",
        RecordNature.MEASURED,
        src or source(),
        **kwargs,
    )


class ScientificRecordTests(unittest.TestCase):
    def test_valid_contract_keeps_stable_and_source_scoped_ids(self) -> None:
        value = record()
        self.assertEqual(value.id, "experiment:one")
        self.assertEqual(value.source.namespace, "pubmed")

    def test_rejects_malformed_stable_identifier(self) -> None:
        with self.assertRaisesRegex(ValueError, "namespaced stable identifier"):
            record("bad id")

    def test_requires_complete_source_metadata_and_valid_digest(self) -> None:
        with self.assertRaisesRegex(ValueError, "version"):
            SourceMetadata("pubmed", "123", " ", "Title")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            source(digest="not-a-digest")

    def test_source_uri_rejects_unsupported_or_malformed_schemes(self) -> None:
        for uri in (
            "javascript:alert(1)",
            "https:///missing-host",
            "https://user:secret@example.test/source",
            "https://example.test:invalid/source",
            "urn:",
            "urn:fixture:source with spaces",
            " https://example.test/source ",
        ):
            with self.subTest(uri=uri):
                with self.assertRaises(ValueError):
                    SourceMetadata("fixture", "source-1", "1", "Fixture", uri=uri)
        self.assertEqual(
            SourceMetadata(
                "fixture", "source-1", "1", "Fixture", uri="urn:fixture:source-1"
            ).uri,
            "urn:fixture:source-1",
        )

    def test_digest_and_flag_validation_reject_wrong_runtime_types(self) -> None:
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            SourceMetadata("fixture", "source-1", "1", "Fixture", content_sha256=7)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            ProvenanceLink("resource:source", "derived_from", input_sha256=7)
        with self.assertRaisesRegex(ValueError, "machine-readable"):
            QualityFlag(None, "warning", "A detail")

    def test_quantity_checks_unit_and_dimension_and_preserves_original(self) -> None:
        amount = Quantity(Decimal("0.5"), "mg", "mass", Decimal("500"), "ug")
        self.assertEqual(amount.original_value, Decimal("500"))
        with self.assertRaisesRegex(ValueError, "incompatible"):
            Quantity(Decimal("2"), "mg", "volume")
        with self.assertRaisesRegex(ValueError, "UCUM"):
            Quantity(Decimal("2"), "madeup", "mass")
        with self.assertRaisesRegex(ValueError, "original unit is incompatible"):
            Quantity(Decimal("2"), "mg", "mass", Decimal("2"), "mL")
        with self.assertRaisesRegex(ValueError, "dimension must not be blank"):
            Quantity(Decimal("2"), "mg", " ")
        with self.assertRaisesRegex(ValueError, "supported dimension"):
            Quantity(Decimal("2"), "mg", "caller_invented")
        with self.assertRaisesRegex(ValueError, "supported dimension"):
            Quantity(Decimal("2"), "mg", "volume_inferred_by_caller")
        with self.assertRaisesRegex(
            ValueError, "original_value must be a finite Decimal"
        ):
            Quantity(Decimal("2"), "mg", "mass", "2")

    def test_missing_and_censored_semantics_are_explicit(self) -> None:
        for reason in MissingReason:
            censored = "limit" in reason.value
            missing = MissingValue(
                reason, Decimal("0.1") if censored else None, "mg" if censored else None
            )
            self.assertEqual(missing.reason, reason)
        self.assertNotEqual(
            MissingValue(MissingReason.NOT_MEASURED),
            MissingValue(MissingReason.BELOW_DETECTION_LIMIT, Decimal("0"), "mg"),
        )
        with self.assertRaisesRegex(ValueError, "both a limit"):
            MissingValue(MissingReason.BELOW_DETECTION_LIMIT)
        with self.assertRaisesRegex(
            ValueError, "limit must be a finite non-negative Decimal"
        ):
            MissingValue(MissingReason.BELOW_DETECTION_LIMIT, "0.1", "mg")

    def test_derived_records_require_input_method_and_version_can_supersede(
        self,
    ) -> None:
        with self.assertRaisesRegex(
            ValueError, "derived records require inputs and method_version"
        ):
            ScientificRecord(
                "derived:result",
                RecordKind.DERIVED,
                "2",
                RecordNature.CALCULATION,
                source(),
            )
        with self.assertRaisesRegex(
            ValueError, "derived records require calculation method and version"
        ):
            ScientificRecord(
                "derived:result",
                RecordKind.DERIVED,
                "2",
                RecordNature.CALCULATION,
                source(),
                provenance=(ProvenanceLink("observation:input", "input"),),
                method_version="mean:1",
            )
        newer = ScientificRecord(
            "observation:ph",
            RecordKind.OBSERVATION,
            "2",
            RecordNature.OBSERVED,
            source(version="2"),
            supersedes="observation:ph-v1",
        )
        self.assertEqual(newer.supersedes, "observation:ph-v1")
        with self.assertRaisesRegex(ValueError, "supersede itself"):
            ScientificRecord(
                "observation:ph",
                RecordKind.OBSERVATION,
                "2",
                RecordNature.OBSERVED,
                source(version="2"),
                supersedes="observation:ph",
            )

    def test_transformation_identity_requires_complete_matching_version(self):
        base = dict(
            provenance=(ProvenanceLink("observation:input", "input", "0" * 64),),
            method_version="mean:1",
            parameters=(("scale", "1"),),
            assumptions=("synthetic",),
            source_kind="calculation",
            acquired_at="2026-01-01T00:00:00+00:00",
            technical_locator="fixture:one",
            calculation_method="mean",
            calculation_version="1",
        )
        with self.assertRaisesRegex(ValueError, "provided together"):
            ScientificRecord(
                "derived:bad",
                RecordKind.DERIVED,
                "1",
                RecordNature.CALCULATION,
                source(),
                **base,
                transformation_id="mean",
            )
        with self.assertRaisesRegex(ValueError, "match method_version"):
            ScientificRecord(
                "derived:bad",
                RecordKind.DERIVED,
                "1",
                RecordNature.CALCULATION,
                source(),
                **base,
                transformation_id="other",
                transformation_version="1",
            )

    def test_provenance_and_quality_flags_are_structured(self) -> None:
        link = ProvenanceLink("experiment:input", "derived_from")
        flag = QualityFlag("range_check", "warning", "Value outside expected range")
        self.assertEqual(link.role, "derived_from")
        self.assertEqual(flag.severity, "warning")
        with self.assertRaisesRegex(ValueError, "severity"):
            QualityFlag("range_check", "urgent", "Check")

    def test_rejects_nonfinite_or_unsupported_values_and_duplicate_provenance(
        self,
    ) -> None:
        with self.assertRaisesRegex(ValueError, "finite"):
            record(values=(("x", Decimal("NaN")),))
        with self.assertRaisesRegex(ValueError, "unsupported type"):
            record(values=(("x", object()),))
        link = ProvenanceLink("resource:source", "derived_from")
        with self.assertRaisesRegex(ValueError, "unique"):
            record(provenance=(link, link))
        with self.assertRaisesRegex(ValueError, "nonblank"):
            SourceMetadata("pubmed", "1", "1", "Title", uri=" ")

    def test_duplicate_classes_and_uncertain_review(self) -> None:
        left = record(src=source(digest="a" * 64))
        self.assertEqual(
            assess_duplicate(
                left, record("experiment:two", source(digest="a" * 64))
            ).classification,
            DuplicateClass.EXACT_CONTENT,
        )
        self.assertEqual(
            assess_duplicate(record(), record("experiment:two")).classification,
            DuplicateClass.SAME_SOURCE_VERSION,
        )
        self.assertEqual(
            assess_duplicate(
                record(src=source(version="1")),
                record("experiment:two", source(version="2")),
            ).classification,
            DuplicateClass.DISTINCT_VERSION,
        )
        probable = assess_duplicate(
            record(),
            record("experiment:two", source("different")),
            probable_semantic_match=True,
        )
        self.assertEqual(probable.classification, DuplicateClass.PROBABLE_SEMANTIC)
        self.assertTrue(probable.review_required)
        self.assertEqual(
            assess_duplicate(
                record(), record("experiment:two", source("different"))
            ).classification,
            DuplicateClass.NO_MATCH,
        )
        self.assertEqual(
            assess_duplicate(record(), record()).classification,
            DuplicateClass.EXACT_IDENTITY,
        )
        conflict = record(values=(("x", Decimal("3")),))
        same_id = assess_duplicate(record(), conflict)
        self.assertEqual(same_id.classification, DuplicateClass.EXACT_IDENTITY)
        self.assertTrue(same_id.review_required)
        self.assertIn("conflicting", same_id.reason)
        semantic = assess_duplicate(
            record(),
            record("experiment:two", source("different")),
            probable_semantic_match=True,
        )
        self.assertIn("no semantic algorithm", semantic.reason)
        # Equal values alone do not establish identity across independent records.
        self.assertEqual(
            assess_duplicate(
                record(values=(("x", Decimal("1")),)),
                record(
                    "experiment:two", source("different"), values=(("x", Decimal("1")),)
                ),
            ).classification,
            DuplicateClass.NO_MATCH,
        )

    def test_evidence_source_types_and_reconstruction_readiness(self) -> None:
        derived = ScientificRecord(
            "derived:value",
            RecordKind.DERIVED,
            "1",
            RecordNature.CALCULATION,
            source(),
            provenance=(ProvenanceLink("observation:input", "input", "0" * 64),),
            method_version="mean:mean-v1",
            parameters=(("scale", "1"),),
            assumptions=("synthetic",),
            source_kind="calculation",
            acquired_at="2026-11-01T10:00:00+03:30",
            technical_locator="fixture:mean",
            calculation_method="mean",
            calculation_version="mean-v1",
        )
        self.assertIn(
            "missing inputs",
            derived.reconstruction_report(set(), {("mean", "mean-v1")}),
        )
        self.assertIn(
            "method version unavailable",
            derived.reconstruction_report({"observation:input"}, set()),
        )
        self.assertTrue(
            derived.reconstruction_report(
                {"observation:input"}, {("mean", "mean-v1")}
            ).startswith("reconstructable")
        )
        with self.assertRaisesRegex(ValueError, "ISO-8601"):
            ScientificRecord(
                "resource:r",
                RecordKind.RESOURCE,
                "1",
                RecordNature.RESOURCE,
                source(),
                acquired_at="yesterday",
            )
        with self.assertRaisesRegex(ValueError, "timezone"):
            ScientificRecord(
                "resource:r",
                RecordKind.RESOURCE,
                "1",
                RecordNature.RESOURCE,
                source(),
                acquired_at="2026-11-01T10:00:00",
            )
        with self.assertRaisesRegex(ValueError, "source type"):
            ScientificRecord(
                "resource:r",
                RecordKind.RESOURCE,
                "1",
                RecordNature.RESOURCE,
                source(),
                source_kind="license",
            )
        with self.assertRaisesRegex(ValueError, "calculation method"):
            ScientificRecord(
                "observation:x",
                RecordKind.OBSERVATION,
                "1",
                RecordNature.CALCULATION,
                source(),
            )

    def test_deterministic_synthetic_reconstruction_and_integrity(self):
        input_record = record("observation:input", values=(("x", Decimal("2")),))
        derived = ScientificRecord(
            "derived:sum",
            RecordKind.DERIVED,
            "1",
            RecordNature.CALCULATION,
            source(),
            values=(("sum", Decimal("5")),),
            provenance=(
                ProvenanceLink(
                    input_record.id,
                    "input",
                    canonical_output_sha256(input_record.values),
                ),
            ),
            method_version="synthetic_sum:1",
            parameters=(("offset", "3"),),
            assumptions=("synthetic fixture only",),
            source_kind="calculation",
            acquired_at="2026-11-01T10:00:00+03:30",
            technical_locator="fixture:sum",
            calculation_method="synthetic_sum",
            calculation_version="1",
            transformation_id="synthetic_sum",
            transformation_version="1",
        )
        registry = MethodRegistry()
        registry.register(
            "synthetic_sum",
            "1",
            lambda inputs, parameters, assumptions: (
                ("sum", inputs[0].values[0][1] + Decimal(dict(parameters)["offset"])),
            ),
        )
        first = registry.reconstruct(derived, {input_record.id: input_record})
        second = registry.reconstruct(derived, {input_record.id: input_record})
        self.assertEqual(first.status, "reconstructed")
        self.assertEqual(first.values, derived.values)
        self.assertEqual(first.output_sha256, second.output_sha256)
        self.assertEqual(first.output_sha256, canonical_output_sha256(derived.values))
        self.assertNotEqual(
            first.output_sha256, canonical_output_sha256((("sum", Decimal("6")),))
        )
        self.assertEqual(
            registry.reconstruct(
                derived,
                {input_record.id: input_record},
                expected_output_sha256="0" * 64,
            ).status,
            "digest_mismatch",
        )
        self.assertEqual(
            registry.reconstruct(
                derived,
                {input_record.id: input_record},
                expected_output_sha256=first.output_sha256,
            ).status,
            "reconstructed",
        )
        self.assertEqual(
            registry.reconstruct(
                derived,
                {input_record.id: input_record},
                expected_output_sha256="",
            ).status,
            "malformed_provenance",
        )

    def test_reconstruction_reports_missing_input_unknown_method_and_malformed_provenance(
        self,
    ):
        derived = ScientificRecord(
            "derived:fixture",
            RecordKind.DERIVED,
            "1",
            RecordNature.CALCULATION,
            source(),
            provenance=(ProvenanceLink("observation:missing", "input", "0" * 64),),
            method_version="synthetic_sum:1",
            parameters=(("offset", "1"),),
            assumptions=("synthetic",),
            source_kind="calculation",
            acquired_at="2026-11-01T10:00:00+03:30",
            technical_locator="fixture:sum",
            calculation_method="synthetic_sum",
            calculation_version="1",
        )
        registry = MethodRegistry()
        self.assertEqual(registry.reconstruct(derived, {}).status, "missing_inputs")
        supplied = {"observation:missing": record("observation:missing")}
        object.__setattr__(
            derived,
            "provenance",
            (
                ProvenanceLink(
                    "observation:missing",
                    "input",
                    canonical_output_sha256(supplied["observation:missing"].values),
                ),
            ),
        )
        self.assertEqual(
            registry.reconstruct(derived, supplied).status, "unknown_method_version"
        )
        registry.register(
            "synthetic_sum",
            "1",
            lambda inputs, parameters, assumptions: (("sum", Decimal("1")),),
        )
        object.__setattr__(derived, "technical_locator", " ")
        self.assertEqual(
            registry.reconstruct(derived, supplied).status, "integrity_mismatch"
        )

    def test_reconstruction_changes_with_input_and_rejects_unavailable_version(self):
        input_record = record("observation:stable", values=(("x", Decimal("2")),))
        derived = ScientificRecord(
            "derived:versioned",
            RecordKind.DERIVED,
            "1",
            RecordNature.CALCULATION,
            source(),
            provenance=(
                ProvenanceLink(
                    input_record.id,
                    "input",
                    canonical_output_sha256(input_record.values),
                ),
            ),
            method_version="synthetic_sum:1",
            parameters=(("offset", "1"),),
            assumptions=("synthetic",),
            source_kind="calculation",
            acquired_at="2026-11-01T10:00:00+03:30",
            technical_locator="fixture:sum",
            calculation_method="synthetic_sum",
            calculation_version="1",
        )
        registry = MethodRegistry()
        registry.register(
            "synthetic_sum",
            "1",
            lambda inputs, parameters, assumptions: (
                ("sum", inputs[0].values[0][1] + Decimal(dict(parameters)["offset"])),
            ),
        )
        before = registry.reconstruct(derived, {input_record.id: input_record})
        self.assertEqual(before.status, "reconstructed")
        self.assertEqual(before.values, (("sum", Decimal("3")),))
        changed = record("observation:stable", values=(("x", Decimal("9")),))
        after = registry.reconstruct(derived, {changed.id: changed})
        self.assertEqual(after.status, "input_mismatch")
        newer = MethodRegistry()
        newer.register(
            "synthetic_sum",
            "2",
            lambda inputs, parameters, assumptions: (("sum", Decimal("0")),),
        )
        self.assertEqual(
            newer.reconstruct(derived, {input_record.id: input_record}).status,
            "unknown_method_version",
        )

    def test_reconstruction_rejects_input_mapping_with_wrong_record_identity(self):
        input_record = record("observation:expected", values=(("x", Decimal("2")),))
        derived = ScientificRecord(
            "derived:identity-check",
            RecordKind.DERIVED,
            "1",
            RecordNature.CALCULATION,
            source(),
            provenance=(
                ProvenanceLink(
                    input_record.id,
                    "input",
                    canonical_output_sha256(input_record.values),
                ),
            ),
            method_version="synthetic_sum:1",
            parameters=(("offset", "1"),),
            assumptions=("synthetic",),
            source_kind="calculation",
            acquired_at="2026-11-01T10:00:00+03:30",
            technical_locator="fixture:sum",
            calculation_method="synthetic_sum",
            calculation_version="1",
        )
        wrong_identity = record("observation:other", values=(("x", Decimal("2")),))
        registry = MethodRegistry()
        registry.register(
            "synthetic_sum",
            "1",
            lambda inputs, parameters, assumptions: (("sum", Decimal("3")),),
        )
        result = registry.reconstruct(derived, {input_record.id: wrong_identity})
        self.assertEqual(result.status, "input_identity_mismatch")
        self.assertEqual(result.message, input_record.id)

    def test_reconstruction_rejects_malformed_input_mapping_and_registry_method(self):
        input_record = record("observation:typed", values=(("x", Decimal("2")),))
        derived = ScientificRecord(
            "derived:typed",
            RecordKind.DERIVED,
            "1",
            RecordNature.CALCULATION,
            source(),
            provenance=(
                ProvenanceLink(
                    input_record.id,
                    "input",
                    canonical_output_sha256(input_record.values),
                ),
            ),
            method_version="synthetic_sum:1",
            parameters=(("offset", "1"),),
            assumptions=("synthetic",),
            source_kind="calculation",
            acquired_at="2026-11-01T10:00:00Z",
            technical_locator="fixture:sum",
            calculation_method="synthetic_sum",
            calculation_version="1",
        )
        registry = MethodRegistry()
        with self.assertRaisesRegex(ValueError, "callable"):
            registry.register("synthetic_sum", "1", None)
        registry.register(
            "synthetic_sum",
            "1",
            lambda inputs, parameters, assumptions: (("sum", Decimal("3")),),
        )
        self.assertEqual(
            registry.reconstruct(derived, {input_record.id: object()}).status,
            "malformed_inputs",
        )


if __name__ == "__main__":
    unittest.main()
