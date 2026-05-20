from __future__ import annotations

import re
from dataclasses import dataclass

from sklearn.metrics.pairwise import cosine_similarity

from ingestion.embeddings import LocalVectorStore


@dataclass(frozen=True)
class RetrievedChunk:
    text: str
    source: str
    score: float


def retrieve_context(vector_store: LocalVectorStore, question: str, top_k: int = 3) -> list[RetrievedChunk]:
    if vector_store.vectorizer is None or vector_store.matrix is None:
        raise ValueError("Vector store is not loaded. Build or load the index before retrieval.")

    query = vector_store.vectorizer.transform([question])
    scores = cosine_similarity(query, vector_store.matrix).flatten()
    ranked_indexes = scores.argsort()[::-1][:top_k]

    return [
        RetrievedChunk(
            text=vector_store.chunks[index].text,
            source=vector_store.chunks[index].source,
            score=float(scores[index]),
        )
        for index in ranked_indexes
    ]


def _is_overview_question(question: str) -> bool:
    question_lower = question.lower()
    overview_terms = ("about", "summary", "summarize", "overview", "main points", "cover")
    return any(term in question_lower for term in overview_terms)


def _extract_title(text: str) -> str | None:
    match = re.search(r"^(.+?)\s+\d+\.", text)
    if not match:
        return None

    return match.group(1).strip(" -")


def _extract_section_names(text: str) -> list[str]:
    sections: list[str] = []
    content_starters = {
        "All",
        "Benefit",
        "Company-issued",
        "Employees",
        "Salaries",
    }

    for match in re.finditer(r"(?:^|\s)\d+\.\s+(.+?)(?=(?:\s+\d+\.\s+)|$)", text):
        words = match.group(1).split()
        heading_words: list[str] = []

        for word in words:
            if heading_words and word in content_starters:
                break
            heading_words.append(word)

        heading = " ".join(heading_words).strip(" .:-")
        if heading and heading not in sections:
            sections.append(heading)

    return sections


def _join_items(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return f"{', '.join(items[:-1])}, and {items[-1]}"


def answer_locally(question: str, retrieved: list[RetrievedChunk]) -> str:
    if not retrieved or retrieved[0].score <= 0:
        return "I do not know based on the provided document."

    is_overview = _is_overview_question(question)
    relevant_chunks = retrieved if is_overview else [chunk for chunk in retrieved if chunk.score > 0]
    relevant_chunks = relevant_chunks or retrieved[:1]
    combined_context = " ".join(chunk.text for chunk in relevant_chunks)
    title = _extract_title(combined_context)
    sections = _extract_section_names(combined_context)
    sources = _join_items([chunk.source for chunk in relevant_chunks])

    if is_overview and sections:
        document_name = title or "The document"
        return (
            f"{document_name} explains company employee policies. "
            f"It covers {_join_items(sections)}.\n\n"
            f"Source: {sources}"
        )

    return (
        f"Based on the most relevant retrieved context, the answer is likely in {sources}.\n\n"
        f"{relevant_chunks[0].text}"
    )
