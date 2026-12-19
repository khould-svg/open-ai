import pytest

from app.retrieval.retriever import retrieve


def test_retrieve_ranks_matching_chunks_and_keeps_metadata():
    chunks = [
        {
            "source": "manual.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "Installation requires Python and Docker.",
        },
        {
            "source": "manual.pdf",
            "page": 2,
            "chunk_index": 1,
            "text": "To configure Docker, set the service port first.",
        },
        {
            "source": "manual.pdf",
            "page": 3,
            "chunk_index": 1,
            "text": "The project has an introductory section.",
        },
    ]

    results = retrieve("configure Docker", chunks, top_k=2)

    assert [result["page"] for result in results] == [2, 1]
    assert results[0]["score"] > results[1]["score"]
    assert results[0]["source"] == "manual.pdf"


def test_retrieve_handles_arabic_text():
    chunks = [
        {
            "source": "arabic.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "يشرح المستند خطوات تثبيت البرنامج.",
        },
        {
            "source": "arabic.pdf",
            "page": 2,
            "chunk_index": 1,
            "text": "هذه فقرة عن إعداد الشبكة.",
        },
    ]

    results = retrieve("خطوات تثبيت البرنامج", chunks)

    assert [result["page"] for result in results] == [1]


def test_retrieve_returns_no_matches_and_validates_input():
    chunks = [
        {
            "source": "manual.pdf",
            "page": 1,
            "chunk_index": 1,
            "text": "The setup guide explains installation.",
        }
    ]

    assert retrieve("unrelated", chunks) == []
    with pytest.raises(ValueError, match="top_k"):
        retrieve("setup", chunks, top_k=0)
    with pytest.raises(ValueError, match="searchable term"):
        retrieve("   ", chunks)
