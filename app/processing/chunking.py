import re
from typing import Iterable, TypedDict


class DocumentChunk(TypedDict):
    source: str
    page: int
    chunk_index: int
    text: str


__all__ = ["DocumentChunk", "chunk_documents", "chunk_text"]


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int | None = None,
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if chunk_overlap is None:
        chunk_overlap = min(200, chunk_size - 1)
    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative")
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    clean_text = _clean_text(text)
    if not clean_text:
        return []

    chunks: list[str] = []
    start = 0

    while start < len(clean_text):
        end = min(start + chunk_size, len(clean_text))
        chunk = clean_text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(clean_text):
            break

        start = end - chunk_overlap

    return chunks


def chunk_documents(
    documents: Iterable[dict],
    chunk_size: int = 1000,
    chunk_overlap: int | None = None,
) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []

    for document in documents:
        source = str(document.get("source", ""))
        page = int(document.get("page", 0))
        text = str(document.get("text", ""))

        for chunk_index, chunk in enumerate(
            chunk_text(text, chunk_size, chunk_overlap),
            start=1,
        ):
            chunks.append(
                {
                    "source": source,
                    "page": page,
                    "chunk_index": chunk_index,
                    "text": chunk,
                }
            )

    return chunks