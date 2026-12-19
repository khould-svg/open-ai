import math
import re
from collections import Counter
from typing import Iterable

from app.processing.chunking import DocumentChunk


class RetrievedChunk(DocumentChunk):
    score: float


_STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "do",
    "does",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
}


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.casefold(), flags=re.UNICODE)


def retrieve(
    query: str,
    chunks: Iterable[DocumentChunk],
    top_k: int = 4,
) -> list[RetrievedChunk]:
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    query_terms = set(_tokenize(query)) - _STOP_WORDS
    if not query_terms:
        raise ValueError("query must contain at least one searchable term")

    documents = list(chunks)
    if not documents:
        return []

    tokenized_documents = [_tokenize(document["text"]) for document in documents]
    document_frequencies: Counter[str] = Counter()
    for tokens in tokenized_documents:
        document_frequencies.update(set(tokens))

    average_length = sum(map(len, tokenized_documents)) / len(tokenized_documents)
    if average_length == 0:
        return []

    document_count = len(documents)
    k1 = 1.5
    b = 0.75
    ranked: list[tuple[int, float]] = []

    for index, tokens in enumerate(tokenized_documents):
        term_frequencies = Counter(tokens)
        document_length = len(tokens)
        score = 0.0

        for term in query_terms:
            frequency = term_frequencies[term]
            if not frequency:
                continue

            inverse_document_frequency = math.log(
                1
                + (document_count - document_frequencies[term] + 0.5)
                / (document_frequencies[term] + 0.5)
            )
            denominator = frequency + k1 * (
                1 - b + b * document_length / average_length
            )
            score += (
                inverse_document_frequency
                * frequency
                * (k1 + 1)
                / denominator
            )

        if score > 0:
            ranked.append((index, score))

    ranked.sort(key=lambda result: result[1], reverse=True)

    return [
        {**documents[index], "score": score}
        for index, score in ranked[:top_k]
    ]