import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from pharma_expert.integrations.local_file_acquisition import acquire_local_file


class LocalFileAcquisitionTests(unittest.TestCase):
    def test_acquires_exact_bytes_under_explicit_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "source.txt"
            content = b"A stable scientific fixture.\r\n"
            path.write_bytes(content)
            source = acquire_local_file(
                path=path,
                allowed_root=root,
                source_id="fixture:local-file",
                version="v1",
                media_type="text/plain",
                acquired_at="2026-12-22T00:00:00Z",
            )
            self.assertEqual(source.artifact.content, content)
            self.assertEqual(
                source.artifact.sha256, hashlib.sha256(content).hexdigest()
            )
            self.assertEqual(source.artifact.byte_size, len(content))

    def test_rejects_traversal_oversize_and_nonexistent_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "corpus"
            root.mkdir()
            outside = parent / "outside.txt"
            outside.write_bytes(b"outside")
            with self.assertRaisesRegex(ValueError, "beneath allowed_root"):
                acquire_local_file(
                    path=outside,
                    allowed_root=root,
                    source_id="fixture:outside",
                    version="v1",
                    media_type="text/plain",
                )
            inside = root / "large.txt"
            inside.write_bytes(b"12345")
            with self.assertRaisesRegex(ValueError, "byte limit"):
                acquire_local_file(
                    path=inside,
                    allowed_root=root,
                    source_id="fixture:large",
                    version="v1",
                    media_type="text/plain",
                    max_bytes=4,
                )

    def test_rejects_same_size_file_mutation_during_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "source.txt"
            path.write_bytes(b"Stable source bytes.")
            real_fstat = os.fstat
            calls = 0

            def changed_metadata(file_descriptor):
                nonlocal calls
                result = real_fstat(file_descriptor)
                calls += 1
                if calls == 2:
                    return SimpleNamespace(
                        st_dev=result.st_dev,
                        st_ino=result.st_ino,
                        st_mode=result.st_mode,
                        st_size=result.st_size,
                        st_mtime_ns=result.st_mtime_ns + 1,
                        st_ctime_ns=result.st_ctime_ns,
                    )
                return result

            with patch(
                "pharma_expert.integrations.local_file_acquisition.os.fstat",
                side_effect=changed_metadata,
            ):
                with self.assertRaisesRegex(ValueError, "changed or was interrupted"):
                    acquire_local_file(
                        path=path,
                        allowed_root=root,
                        source_id="fixture:mutating-file",
                        version="v1",
                        media_type="text/plain",
                    )

    def test_rejects_actual_same_size_file_mutation_during_read(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "source.txt"
            path.write_bytes(b"original")
            original_open = Path.open

            class _MutatingHandle:
                def __init__(self, handle):
                    self.handle = handle

                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    self.handle.close()

                def fileno(self):
                    return self.handle.fileno()

                def read(self, size):
                    content = self.handle.read(size)
                    with original_open(path, "r+b") as writer:
                        writer.seek(0)
                        writer.write(b"mutated!")
                        writer.flush()
                    return content

            def patched_open(selected, mode="r", *args, **kwargs):
                handle = original_open(selected, mode, *args, **kwargs)
                if selected == path and mode == "rb":
                    return _MutatingHandle(handle)
                return handle

            with patch.object(Path, "open", new=patched_open):
                with self.assertRaisesRegex(ValueError, "changed or was interrupted"):
                    acquire_local_file(
                        path=path,
                        allowed_root=root,
                        source_id="fixture:mutating-file",
                        version="v1",
                        media_type="text/plain",
                    )

    def test_local_html_structural_acquisition_preserves_original_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "fixture.html"
            content = b"<h1>Synthetic heading</h1><p>Clinical evidence fixture.</p>"
            path.write_bytes(content)
            source = acquire_local_file(
                path=path,
                allowed_root=root,
                source_id="fixture:local-html",
                version="v1",
                media_type="text/html",
                acquired_at="2026-12-22T00:00:00Z",
            )
            self.assertEqual(source.artifact.content, content)
            self.assertEqual(
                [chunk.locator for chunk in source.chunks], ["html:h1:1", "html:p:1"]
            )
            self.assertEqual(source.chunks[1].text, "Clinical evidence fixture.")

    def test_local_pdf_path_can_use_versioned_ocr_fallback(self):
        from test_pdf_source import make_pdf

        class SyntheticOcr:
            parser_identity = "ocr-local-file-test-v1"

            def extract_page(self, content: bytes, page_number: int) -> str:
                return "Scanned pharmaceutical source text."

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "scanned.pdf"
            content = make_pdf(("",))
            path.write_bytes(content)
            source = acquire_local_file(
                path=path,
                allowed_root=root,
                source_id="fixture:local-pdf-ocr",
                version="v1",
                media_type="application/pdf",
                ocr_adapter=SyntheticOcr(),
            )
            self.assertEqual(source.artifact.content, content)
            self.assertIn("+ocr-local-file-test-v1", source.artifact.parser_version)
            self.assertEqual(
                source.chunks[0].text, "Scanned pharmaceutical source text."
            )

    def test_local_pdf_path_uses_shared_parser(self):
        from test_pdf_source import make_pdf

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "fixture.pdf"
            content = make_pdf(("synthetic document",))
            path.write_bytes(content)
            source = acquire_local_file(
                path=path,
                allowed_root=root,
                source_id="fixture:local-pdf",
                version="v1",
                media_type="application/pdf",
            )
            self.assertEqual(source.artifact.content, content)
            self.assertTrue(source.chunks[0].locator.startswith("page:1"))


if __name__ == "__main__":
    unittest.main()
