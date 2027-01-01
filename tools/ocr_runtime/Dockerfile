FROM python:3.13-slim-bookworm

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        fonts-dejavu-core \
        poppler-utils \
        tesseract-ocr \
        tesseract-ocr-eng \
        tesseract-ocr-fra \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --no-cache-dir --no-compile \
    Pillow==12.1.0 \
    pypdf==7.4.2 \
    reportlab==4.4.10

CMD ["python", "tools/ocr_runtime/run_runtime.py"]
