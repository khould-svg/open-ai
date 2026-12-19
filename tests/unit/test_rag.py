import pytest

from app.pipeline.rag import answer_question


def test_answer_question_returns_extracts_with_citations(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "offline")
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    chunks = [
        {
            "source": "manual.pdf",
            "page": 4,
            "chunk_index": 1,
            "text": "The server listens on port 8501.",
        },
        {
            "source": "manual.pdf",
            "page": 5,
            "chunk_index": 1,
            "text": "The database stores user preferences.",
        },
    ]

    response = answer_question("Which port does the server use?", chunks)

    assert response["used_llm"] is False
    assert [source["page"] for source in response["sources"]] == [4]
    assert "8501" in response["answer"]


def test_answer_question_reports_when_no_source_matches(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "offline")
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    chunks = [
        {
            "source": "manual.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "The setup guide explains installation.",
        }
    ]

    response = answer_question("unrelated topic", chunks)

    assert response["sources"] == []
    assert response["used_llm"] is False


def test_answer_question_rejects_empty_question():
    with pytest.raises(ValueError, match="question"):
        answer_question(" ", [])
