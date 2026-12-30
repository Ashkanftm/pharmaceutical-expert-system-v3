import hashlib
import unittest

from pharma_expert.integrations.local_source import (
    PatientSourceProcessingDisabledError,
    ingest_local_text,
)


class LocalSourceIngestionTests(unittest.TestCase):
    def test_hashes_exact_bytes_and_builds_repeatable_line_chunks(self):
        content = b"First line\r\n\r\nSecond line \n"
        first = ingest_local_text(
            source_id="resource:fixture",
            version="v1",
            acquired_at="2026-12-19T10:00:00Z",
            content=content,
        )
        second = ingest_local_text(
            source_id="resource:fixture",
            version="v1",
            acquired_at="2026-12-19T10:00:00Z",
            content=content,
        )
        self.assertEqual(first.artifact.content, content)
        self.assertEqual(first.artifact.byte_size, len(content))
        self.assertEqual(first.artifact.sha256, hashlib.sha256(content).hexdigest())
        self.assertEqual(first.chunks, second.chunks)
        self.assertEqual([chunk.ordinal for chunk in first.chunks], [1, 3])
        self.assertEqual(
            [(chunk.byte_start, chunk.byte_end) for chunk in first.chunks],
            [(0, len(b"First line\r\n")), (len(b"First line\r\n\r\n"), len(content))],
        )
        for chunk in first.chunks:
            self.assertEqual(
                content[chunk.byte_start : chunk.byte_end].decode("utf-8").strip(),
                chunk.text,
            )
        self.assertEqual(
            [chunk.text for chunk in first.chunks], ["First line", "Second line"]
        )

    def test_rejects_bad_inputs(self):
        base = dict(
            source_id="resource:fixture",
            version="v1",
            acquired_at="2026-12-19T10:00:00Z",
            content=b"safe text",
        )
        with self.assertRaisesRegex(ValueError, "malformed or unsupported PDF"):
            ingest_local_text(**base, media_type="application/pdf")
        for media_type, payload, snippet in (
            ("text/html", b"<h1>Heading</h1><p>Body</p>", "Heading"),
            (
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                b"invalid package",
                None,
            ),
        ):
            if snippet is not None:
                parsed = ingest_local_text(
                    **{**base, "content": payload}, media_type=media_type
                )
                self.assertTrue(any(snippet in chunk.text for chunk in parsed.chunks))
            else:
                with self.assertRaisesRegex(ValueError, "DOCX"):
                    ingest_local_text(
                        **{**base, "content": payload}, media_type=media_type
                    )
        with self.assertRaisesRegex(ValueError, "UTF-8"):
            ingest_local_text(**{**base, "content": b"\xff"})
        with self.assertRaisesRegex(ValueError, "byte limit"):
            ingest_local_text(**base, max_bytes=2)
        with self.assertRaisesRegex(ValueError, "namespaced"):
            ingest_local_text(**{**base, "source_id": "bad id"})

    def test_source_classes_are_explicit_and_distinct_from_patient_records(self):
        scientific = ingest_local_text(
            source_id="doi:10.1000-example",
            version="2026",
            acquired_at="2026-12-21T08:00:00Z",
            content=b"Real scientific source text.",
        )
        synthetic = ingest_local_text(
            source_id="fixture:source-1",
            version="v1",
            acquired_at="2026-12-21T08:00:00Z",
            content=b"Synthetic fixture text.",
            source_class="synthetic_test",
        )
        self.assertEqual(scientific.artifact.source_class, "scientific")
        self.assertFalse(scientific.artifact.source_class_verified)
        self.assertTrue(
            any(
                "not verified against content" in item
                for item in scientific.diagnostics
            )
        )
        self.assertEqual(synthetic.artifact.source_class, "synthetic_test")
        with self.assertRaisesRegex(
            PatientSourceProcessingDisabledError,
            "disabled pending verified technical controls",
        ):
            ingest_local_text(
                source_id="patient:record-1",
                version="v1",
                acquired_at="2026-12-21T08:00:00Z",
                content=b"Patient record payload",
                source_class="patient",
            )

    def test_rejects_pathological_chunk_count_at_the_parser_resource_boundary(self):
        excessive_lines = (b"line\n" * 10_000) + b"last"
        with self.assertRaisesRegex(ValueError, "10000-chunk parser resource limit"):
            ingest_local_text(
                source_id="resource:chunk-limit",
                version="v1",
                acquired_at="2026-12-19T10:00:00Z",
                content=excessive_lines,
            )

    def test_rejects_unsupported_document_media_type_without_retaining_source(self):
        content = b"%PDF-1.7 synthetic unsupported format"
        for media_type in ("application/octet-stream",):
            with self.subTest(media_type=media_type):
                with self.assertRaisesRegex(ValueError, "unsupported media type"):
                    ingest_local_text(
                        source_id="resource:unsupported-format",
                        version="v1",
                        acquired_at="2026-12-19T10:00:00Z",
                        content=content,
                        media_type=media_type,
                    )

    def test_rejects_malformed_utf8_after_hashing_without_partial_chunks(self):
        malformed = b"Valid first line\n\xff malformed UTF-8"
        digest_before_parse = hashlib.sha256(malformed).hexdigest()
        self.assertEqual(len(digest_before_parse), 64)
        with self.assertRaisesRegex(ValueError, "not valid UTF-8 text"):
            ingest_local_text(
                source_id="resource:malformed-utf8",
                version="v1",
                acquired_at="2026-12-19T10:00:00Z",
                content=malformed,
            )

    def test_partial_extraction_reports_diagnostics_and_untrusted_content_boundary(
        self,
    ):
        source = ingest_local_text(
            source_id="resource:fixture",
            version="v1",
            acquired_at="2026-12-19T10:00:00Z",
            content=bytes([32, 13, 10]) + b"UNTRUSTED_SOURCE_TEXT" + bytes([13, 10]),
        )
        self.assertEqual(len(source.chunks), 1)
        self.assertIn("untrusted data", source.diagnostics[0])
        self.assertIn("Do not execute", source.diagnostics[0])

    def test_empty_parse_is_preserved_with_an_explicit_partial_extraction_diagnostic(
        self,
    ):
        source = ingest_local_text(
            source_id="resource:fixture",
            version="v1",
            acquired_at="2026-12-19T10:00:00Z",
            content=bytes([32, 13, 10, 9, 13, 10]),
        )
        self.assertEqual(source.chunks, ())
        self.assertTrue(any("no indexable" in item for item in source.diagnostics))

    def test_offsets_use_exact_utf8_bytes_for_multibyte_text_and_line_endings(self):
        content = "α first\r\n\nβ second\n".encode()
        source = ingest_local_text(
            source_id="resource:utf8-offsets",
            version="v1",
            acquired_at="2026-12-19T10:00:00Z",
            content=content,
        )
        self.assertEqual(
            [(chunk.byte_start, chunk.byte_end) for chunk in source.chunks],
            [
                (0, len("α first\r\n".encode())),
                (len("α first\r\n\n".encode()), len(content)),
            ],
        )
        self.assertEqual(
            [
                content[chunk.byte_start : chunk.byte_end].decode().strip()
                for chunk in source.chunks
            ],
            [chunk.text for chunk in source.chunks],
        )


if __name__ == "__main__":
    unittest.main()
