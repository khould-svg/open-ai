
from pathlib import Path

import pytest

from app.ingestion.pdf_loader import load_pdf


PDF_PATH = Path("data/pdfs/practice.pdf")


def test_load_pdf_returns_pages():
    documents = load_pdf(str(PDF_PATH))

    assert len(documents) > 0


def test_load_pdf_preserves_source_and_page():
    documents = load_pdf(str(PDF_PATH))

    first_page = documents[0]

    assert first_page["source"] == "practice.pdf"
    assert first_page["page"] == 1
    assert isinstance(first_page["text"], str)


def test_load_pdf_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_pdf("data/pdfs/missing.pdf")


def test_load_pdf_rejects_non_pdf_file():
    with pytest.raises(ValueError):
        load_pdf("data/pdfs/example.txt")
