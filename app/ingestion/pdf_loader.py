
from pathlib import Path
from typing import TypedDict

import pymupdf


class PDFDocument(TypedDict):
    source: str
    page: int
    text: str


__all__ = ["PDFDocument", "load_pdf"]


def load_pdf(file_path: str) -> list[PDFDocument]:
    """
    Extract selectable text from every page in a PDF.

    Returns:
        A list of dictionaries containing:
        - source: PDF filename
        - page: Page number
        - text: Extracted page text
    """

    pdf_path = Path(file_path)

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("File must have a PDF extension")

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    documents: list[PDFDocument] = []

    with pymupdf.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()
            documents.append(
                {
                    "source": pdf_path.name,
                    "page": page_number,
                    "text": text,
                }
            )

    return documents
