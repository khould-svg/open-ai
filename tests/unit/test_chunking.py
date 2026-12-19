import pytest

from app.processing.chunking import chunk_documents, chunk_text


def test_chunk_text_normalizes_whitespace():
    chunks = chunk_text("  مرحبا\n    بالعالم  ", chunk_size=100)

    assert chunks == ["مرحبا بالعالم"]


def test_chunk_text_respects_size_and_overlap():
    chunks = chunk_text("abcdefghij", chunk_size=6, chunk_overlap=2)

    assert chunks == ["abcdef", "efghij"]


def test_chunk_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("text", chunk_size=10, chunk_overlap=10)


def test_chunk_documents_preserves_metadata():
    chunks = chunk_documents(
        [{"source": "practice.pdf", "page": 2, "text": "First page text"}],
        chunk_size=100,
    )

    assert chunks == [
        {
            "source": "practice.pdf",
            "page": 2,
            "chunk_index": 1,
            "text": "First page text",
        }
    ]


def test_chunk_documents_skips_empty_text():
    chunks = chunk_documents(
        [{"source": "practice.pdf", "page": 1, "text": "   "}],
    )

    assert chunks == []
