import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from pharma_expert.integrations.pdf_ocr import (
    PdfOcrError,
    PdfOcrUnavailableError,
    TesseractPdfOcrAdapter,
)


class TesseractPdfOcrAdapterTests(unittest.TestCase):
    def test_renders_and_ocr_page_without_shell_and_returns_utf8_text(self):
        adapter = TesseractPdfOcrAdapter(languages=("eng", "fas"))
        commands = []

        def run(command, **kwargs):
            commands.append((command, kwargs))
            if command[0] == "pdftoppm":
                Path(command[-1] + ".png").write_bytes(b"bounded-image")
            elif command[0] == "tesseract":
                Path(command[2] + ".txt").write_text(
                    "Recognized pharmaceutical text.\n", encoding="utf-8"
                )
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        with patch(
            "pharma_expert.integrations.pdf_ocr.subprocess.run", side_effect=run
        ):
            result = adapter.extract_page(b"%PDF-1.7 synthetic", 3)

        self.assertEqual(result, "Recognized pharmaceutical text.")
        self.assertEqual(len(commands), 2)
        self.assertEqual(commands[0][0][1:7], ["-f", "3", "-l", "3", "-r", "200"])
        self.assertIn("eng+fas", commands[1][0])
        self.assertTrue(all(item[1]["shell"] is False for item in commands))
        self.assertTrue(
            all(item[1]["timeout"] == adapter.timeout_seconds for item in commands)
        )

    def test_rejects_invalid_input_and_page_number_before_spawning_tools(self):
        adapter = TesseractPdfOcrAdapter()
        with patch("pharma_expert.integrations.pdf_ocr.subprocess.run") as run:
            with self.assertRaises(PdfOcrError):
                adapter.extract_page(b"not a PDF", 1)
            with self.assertRaises(PdfOcrError):
                adapter.extract_page(b"%PDF-1.7", 0)
            run.assert_not_called()

    def test_maps_missing_executables_to_unavailable(self):
        adapter = TesseractPdfOcrAdapter()
        with patch(
            "pharma_expert.integrations.pdf_ocr.shutil.which", return_value=None
        ):
            with self.assertRaises(PdfOcrUnavailableError):
                _ = adapter.parser_identity

    def test_parser_identity_fingerprints_selected_language_models(self):
        adapter = TesseractPdfOcrAdapter(languages=("eng", "fas"))

        with tempfile.TemporaryDirectory() as directory:
            data_directory = Path(directory)
            (data_directory / "eng.traineddata").write_bytes(b"english-model-v1")
            (data_directory / "fas.traineddata").write_bytes(b"persian-model-v1")

            def run(command, **kwargs):
                if command[0] == "pdftoppm":
                    return SimpleNamespace(
                        returncode=0,
                        stdout="",
                        stderr="pdftoppm version 24.02.0",
                    )
                if command[1] == "--version":
                    return SimpleNamespace(
                        returncode=0, stdout="tesseract 5.3.0\n", stderr=""
                    )
                if command[1] == "--list-langs":
                    return SimpleNamespace(
                        returncode=0,
                        stdout=(
                            f'List of available languages in "{data_directory}" (2):\n'
                            "eng\nfas\n"
                        ),
                        stderr="",
                    )
                raise AssertionError(f"Unexpected OCR command: {command}")

            with (
                patch(
                    "pharma_expert.integrations.pdf_ocr.shutil.which",
                    return_value="/usr/bin/fake",
                ),
                patch(
                    "pharma_expert.integrations.pdf_ocr.subprocess.run",
                    side_effect=run,
                ),
            ):
                first_identity = adapter.parser_identity
                (data_directory / "fas.traineddata").write_bytes(
                    b"persian-model-v2"
                )
                second_identity = adapter.parser_identity

        self.assertIn("-models-sha256-", first_identity)
        self.assertNotEqual(first_identity, second_identity)

    def test_parser_identity_fails_closed_when_selected_language_data_is_missing(self):
        adapter = TesseractPdfOcrAdapter(languages=("eng", "fas"))

        with tempfile.TemporaryDirectory() as directory:
            data_directory = Path(directory)
            (data_directory / "eng.traineddata").write_bytes(b"english-model")

            def run(command, **kwargs):
                if command[0] == "pdftoppm":
                    return SimpleNamespace(
                        returncode=0,
                        stdout="",
                        stderr="pdftoppm version 24.02.0",
                    )
                if command[1] == "--version":
                    return SimpleNamespace(
                        returncode=0, stdout="tesseract 5.3.0\n", stderr=""
                    )
                if command[1] == "--list-langs":
                    return SimpleNamespace(
                        returncode=0,
                        stdout=(
                            f'List of available languages in "{data_directory}" (1):\n'
                            "eng\n"
                        ),
                        stderr="",
                    )
                raise AssertionError(f"Unexpected OCR command: {command}")

            with (
                patch(
                    "pharma_expert.integrations.pdf_ocr.shutil.which",
                    return_value="/usr/bin/fake",
                ),
                patch(
                    "pharma_expert.integrations.pdf_ocr.subprocess.run",
                    side_effect=run,
                ),
                self.assertRaises(PdfOcrUnavailableError),
            ):
                _ = adapter.parser_identity

    def test_maps_timeout_and_nonzero_exit_to_bounded_ocr_errors(self):
        adapter = TesseractPdfOcrAdapter()
        with patch(
            "pharma_expert.integrations.pdf_ocr.subprocess.run",
            side_effect=subprocess.TimeoutExpired("tesseract", 45),
        ):
            with tempfile.TemporaryDirectory() as directory:
                pdf = Path(directory) / "input.pdf"
                pdf.write_bytes(b"%PDF-1.7 synthetic")
                with self.assertRaisesRegex(PdfOcrError, "time limit"):
                    adapter._run(["tesseract", str(pdf)], "Tesseract OCR")

        with patch(
            "pharma_expert.integrations.pdf_ocr.subprocess.run",
            return_value=SimpleNamespace(returncode=1, stdout=b"", stderr=b"failure"),
        ):
            with self.assertRaisesRegex(PdfOcrError, "failed"):
                adapter._run(["tesseract", "input.png"], "Tesseract OCR")

    def test_rejects_oversized_rendered_image(self):
        adapter = TesseractPdfOcrAdapter()

        def run(command, **kwargs):
            if command[0] == "pdftoppm":
                Path(command[-1] + ".png").write_bytes(b"x" * (24 * 1024 * 1024 + 1))
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        with patch(
            "pharma_expert.integrations.pdf_ocr.subprocess.run", side_effect=run
        ):
            with self.assertRaisesRegex(PdfOcrError, "image byte limit"):
                adapter.extract_page(b"%PDF-1.7 synthetic", 1)

    def test_rejects_unsafe_language_and_resource_configuration(self):
        for kwargs in (
            {"languages": ("eng;touch /tmp/pwned",)},
            {"languages": ("eng", "eng")},
            {"dpi": 500},
            {"max_dimension": 9000},
            {"timeout_seconds": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                TesseractPdfOcrAdapter(**kwargs)


if __name__ == "__main__":
    unittest.main()
