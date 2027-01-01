"""Optional, bounded PDF OCR through Poppler and Tesseract command-line tools.

The core parser has no mandatory OCR dependency. Deployments opt in by installing
Poppler's pdftoppm and Tesseract with the required language data.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

MAX_OCR_PDF_BYTES = 128 * 1024 * 1024
MAX_RENDERED_IMAGE_BYTES = 24 * 1024 * 1024
MAX_OCR_TEXT_BYTES = 1024 * 1024


class PdfOcrError(RuntimeError):
    """A configured OCR operation failed for one PDF page."""


class PdfOcrUnavailableError(PdfOcrError):
    """The optional OCR runtime is not installed or not executable."""


class PdfPageOcrAdapter(Protocol):
    """Structural protocol for deterministic, version-identifiable PDF OCR."""

    @property
    def parser_identity(self) -> str: ...

    def extract_page(self, content: bytes, page_number: int) -> str: ...


@dataclass(frozen=True, slots=True)
class TesseractPdfOcrAdapter:
    """Render one PDF page with Poppler and OCR it with Tesseract.

    No shell is used. Input, rendered image, execution time and output are
    bounded. The original PDF bytes remain the authoritative raw artifact.
    Encrypted-PDF password forwarding is intentionally unsupported because
    Poppler accepts passwords as command-line arguments on common platforms.
    """

    languages: tuple[str, ...] = ("eng",)
    dpi: int = 200
    max_dimension: int = 2400
    timeout_seconds: float = 45.0
    pdftoppm_executable: str = "pdftoppm"
    tesseract_executable: str = "tesseract"

    def __post_init__(self) -> None:
        if (
            not isinstance(self.languages, tuple)
            or not self.languages
            or any(
                not isinstance(language, str)
                or not re.fullmatch(r"[A-Za-z0-9_]{2,16}", language)
                for language in self.languages
            )
            or len(self.languages) > 3
            or len(set(self.languages)) != len(self.languages)
        ):
            raise ValueError("OCR languages must be unique Tesseract language codes")
        if (
            not isinstance(self.dpi, int)
            or isinstance(self.dpi, bool)
            or not 100 <= self.dpi <= 400
        ):
            raise ValueError("OCR DPI must be an integer from 100 to 400")
        if (
            not isinstance(self.max_dimension, int)
            or isinstance(self.max_dimension, bool)
            or not 1000 <= self.max_dimension <= 4000
        ):
            raise ValueError("OCR maximum dimension must be from 1000 to 4000 pixels")
        if (
            not isinstance(self.timeout_seconds, (int, float))
            or isinstance(self.timeout_seconds, bool)
            or not 1 <= self.timeout_seconds <= 300
        ):
            raise ValueError("OCR timeout must be from 1 to 300 seconds")
        if not self.pdftoppm_executable or not self.tesseract_executable:
            raise ValueError("OCR executable names must be nonblank")

    @property
    def parser_identity(self) -> str:
        poppler = self._version(self.pdftoppm_executable, "-v", "pdftoppm")
        tesseract = self._version(self.tesseract_executable, "--version", "tesseract")
        return (
            f"ocr-tesseract-{self._safe_version(tesseract)}"
            f"-poppler-{self._safe_version(poppler)}"
            f"-lang-{'_'.join(self.languages)}-dpi-{self.dpi}"
            f"-maxdim-{self.max_dimension}-psm-3-oem-1"
            f"-models-sha256-{self._language_data_digest()}"
        )

    @staticmethod
    def _safe_version(value: str) -> str:
        return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_")

    def extract_page(self, content: bytes, page_number: int) -> str:
        if (
            not isinstance(content, bytes)
            or not content
            or len(content) > MAX_OCR_PDF_BYTES
            or not content.startswith(b"%PDF-")
        ):
            raise PdfOcrError("OCR input is not a valid PDF within the byte limit")
        if (
            not isinstance(page_number, int)
            or isinstance(page_number, bool)
            or not 1 <= page_number <= 7000
        ):
            raise PdfOcrError("OCR page number is outside the supported range")

        with tempfile.TemporaryDirectory(prefix="pharma-pdf-ocr-") as directory:
            root = Path(directory)
            pdf_path = root / "source.pdf"
            image_prefix = root / "page"
            image_path = root / "page.png"
            output_base = root / "recognized"
            output_path = root / "recognized.txt"
            pdf_path.write_bytes(content)

            render_command = [
                self.pdftoppm_executable,
                "-f",
                str(page_number),
                "-l",
                str(page_number),
                "-r",
                str(self.dpi),
                "-scale-to",
                str(self.max_dimension),
                "-singlefile",
                "-png",
                str(pdf_path),
                str(image_prefix),
            ]
            self._run(render_command, "PDF page rendering")
            if not image_path.is_file():
                raise PdfOcrError("PDF renderer produced no page image")
            image_size = image_path.stat().st_size
            if not 0 < image_size <= MAX_RENDERED_IMAGE_BYTES:
                raise PdfOcrError("Rendered PDF page exceeds the image byte limit")

            ocr_command = [
                self.tesseract_executable,
                str(image_path),
                str(output_base),
                "-l",
                "+".join(self.languages),
                "--oem",
                "1",
                "--psm",
                "3",
            ]
            self._run(ocr_command, "Tesseract OCR")
            if not output_path.is_file():
                raise PdfOcrError("Tesseract produced no text output")
            output_size = output_path.stat().st_size
            if output_size > MAX_OCR_TEXT_BYTES:
                raise PdfOcrError("OCR text exceeds the per-page output limit")
            try:
                text = output_path.read_text(encoding="utf-8", errors="strict")
            except UnicodeDecodeError as error:
                raise PdfOcrError("Tesseract output is not valid UTF-8") from error
            return text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")

    def _run(self, command: list[str], operation: str) -> None:
        try:
            result = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                check=False,
                timeout=self.timeout_seconds,
                shell=False,
            )
        except FileNotFoundError as error:
            raise PdfOcrUnavailableError(
                "Optional OCR runtime requires pdftoppm and Tesseract."
            ) from error
        except subprocess.TimeoutExpired as error:
            raise PdfOcrError(f"{operation} exceeded its time limit") from error
        if result.returncode != 0:
            raise PdfOcrError(
                f"{operation} failed; check OCR runtime and language data"
            )

    @staticmethod
    def _version(executable: str, argument: str, label: str) -> str:
        if shutil.which(executable) is None:
            raise PdfOcrUnavailableError(
                f"Optional OCR executable is unavailable: {label}"
            )
        try:
            result = subprocess.run(
                [executable, argument],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=False,
                timeout=5,
                shell=False,
                text=True,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise PdfOcrUnavailableError(
                f"Could not identify the optional OCR executable: {label}"
            ) from error
        output = result.stdout or result.stderr
        if result.returncode != 0 or not output.strip():
            raise PdfOcrUnavailableError(
                f"Could not identify the optional OCR executable: {label}"
            )
        first_line = output.splitlines()[0].strip()
        return first_line[:20]

    def _language_data_digest(self) -> str:
        """Fingerprint the exact installed Tesseract models selected for OCR."""
        try:
            result = subprocess.run(
                [self.tesseract_executable, "--list-langs"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=False,
                timeout=5,
                shell=False,
                text=True,
            )
        except (OSError, subprocess.TimeoutExpired, UnicodeError) as error:
            raise PdfOcrUnavailableError(
                "Could not identify installed Tesseract language data."
            ) from error

        output = result.stdout or result.stderr
        header = next(
            (
                line.strip()
                for line in output.splitlines()
                if line.strip().lower().startswith(
                    "list of available languages in "
                )
            ),
            None,
        )
        if result.returncode != 0 or header is None:
            raise PdfOcrUnavailableError(
                "Tesseract did not identify its language-data directory."
            )

        location = header[header.lower().find(" in ") + 4 :]
        location = re.sub(r"\s+\(\d+\):\s*$", "", location).strip()
        location = location.strip("\"'")
        try:
            data_directory = Path(location).expanduser().resolve(strict=True)
        except (OSError, RuntimeError) as error:
            raise PdfOcrUnavailableError(
                "Tesseract language-data directory is unavailable."
            ) from error
        if not data_directory.is_dir():
            raise PdfOcrUnavailableError(
                "Tesseract language-data path is not a directory."
            )

        fingerprint = hashlib.sha256()
        for language in self.languages:
            model_path = data_directory / f"{language}.traineddata"
            model_hash = hashlib.sha256()
            try:
                with model_path.open("rb") as model:
                    for block in iter(lambda: model.read(1024 * 1024), b""):
                        model_hash.update(block)
            except OSError as error:
                raise PdfOcrUnavailableError(
                    f"Selected Tesseract language data is unavailable: {language}"
                ) from error
            fingerprint.update(language.encode("ascii"))
            fingerprint.update(b"\0")
            fingerprint.update(model_hash.digest())
        return fingerprint.hexdigest()
