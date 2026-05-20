from __future__ import annotations

from dataclasses import dataclass

from ingestion.loader import Document


@dataclass(frozen=True)
class TextChunk:
    text: str
    source: str


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> list[str]:
    words = text.split()
    if not words:
        return []

    chunks: list[str] = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start = max(end - overlap, start + 1)

    return chunks


def chunk_documents(
    documents: list[Document],
    chunk_size: int = 700,
    overlap: int = 120,
) -> list[TextChunk]:
    chunks: list[TextChunk] = []

    for document in documents:
        for index, chunk in enumerate(chunk_text(document.text, chunk_size, overlap), start=1):
            chunks.append(TextChunk(text=chunk, source=f"{document.source} chunk {index}"))

    return chunks
