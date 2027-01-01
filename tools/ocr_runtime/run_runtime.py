"""Exercise real Poppler/Tesseract OCR on a synthetic scanned PDF."""

from __future__ import annotations

import hashlib
import io
import json
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from pharma_expert.integrations.pdf_ocr import TesseractPdfOcrAdapter
from pharma_expert.integrations.pdf_source import iter_pdf_pages, pdf_parser_version


def _synthetic_scanned_pdf() -> bytes:
    image = Image.new("RGB", (1700, 2200), "white")
    draw = ImageDraw.Draw(image)
    font_path = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    font = ImageFont.truetype(str(font_path), 72)

    lines = (
        "PHARMACEUTICAL QUALITY CONTROL",
        "SYNTHETIC BATCH V3 2027",
        "ECHANTILLON PHARMACEUTIQUE",
        "CONTROLE QUALITE DES MEDICAMENTS",
    )
    for index, line in enumerate(lines):
        draw.text((120, 220 + index * 390), line, font=font, fill="black")

    image_buffer = io.BytesIO()
    image.save(image_buffer, format="PNG", optimize=False)

    pdf_buffer = io.BytesIO()
    document = canvas.Canvas(
        pdf_buffer,
        pagesize=(612, 792),
        pageCompression=1,
    )
    document.drawImage(
        ImageReader(io.BytesIO(image_buffer.getvalue())),
        0,
        0,
        width=612,
        height=792,
    )
    document.save()
    return pdf_buffer.getvalue()


def _ascii_upper(value: str) -> str:
    return (
        unicodedata.normalize("NFKD", value)
        .encode("ascii", errors="ignore")
        .decode("ascii")
        .upper()
    )


def main() -> None:
    adapter = TesseractPdfOcrAdapter(languages=("eng", "fra"))
    content = _synthetic_scanned_pdf()
    parser_version = pdf_parser_version(adapter)

    rows = list(
        iter_pdf_pages(
            source_id="synthetic:ocr-runtime-fixture",
            version="v1",
            acquired_at="2027-01-01T00:00:00Z",
            content=content,
            declared_source_class="synthetic_test",
            ocr_adapter=adapter,
        )
    )

    if len(rows) != 1:
        raise AssertionError(f"Expected one OCR page, received {len(rows)}")
    page_number, extracted_text, status, chunks = rows[0]
    if page_number != 1 or status != "extracted" or not chunks:
        raise AssertionError(
            f"OCR did not produce an extracted page: status={status!r}"
        )

    normalized = _ascii_upper(extracted_text)
    required_tokens = (
        "PHARMACEUTICAL",
        "SYNTHETIC",
        "ECHANTILLON",
        "PHARMACEUTIQUE",
        "CONTROLE",
        "MEDICAMENTS",
    )
    missing = [token for token in required_tokens if token not in normalized]
    if missing:
        raise AssertionError(
            f"OCR missed expected multilingual fixture tokens: {missing}; "
            f"recognized text={extracted_text!r}"
        )

    if "-lang-eng_fra-" not in parser_version:
        raise AssertionError("Parser identity omitted the selected OCR languages")
    if "-models-sha256-" not in parser_version:
        raise AssertionError("Parser identity omitted the OCR model fingerprint")

    print(
        json.dumps(
            {
                "status": "passed",
                "fixture": "synthetic scanned English/French PDF",
                "page_status": status,
                "chunk_count": len(chunks),
                "recognized_tokens": list(required_tokens),
                "parser_version": parser_version,
                "source_sha256": hashlib.sha256(content).hexdigest(),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
