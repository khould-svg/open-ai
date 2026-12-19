from pathlib import Path

from app.ingestion.pdf_loader import load_pdf
from app.pipeline.rag import answer_question
from app.processing.chunking import chunk_documents


def test_practice_pdf_answers_ocr_question_with_page_citation(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "offline")
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    pdf_path = Path(__file__).parents[2] / "data" / "pdfs" / "practice.pdf"
    chunks = chunk_documents(load_pdf(str(pdf_path)))

    response = answer_question("What is OCR used for?", chunks)

    assert "machine-readable characters" in response["answer"]
    assert any(source["page"] == 3 for source in response["sources"])
