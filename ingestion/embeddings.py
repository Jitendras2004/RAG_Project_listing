from __future__ import annotations

import pickle
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

from ingestion.chunking import TextChunk


class LocalVectorStore:
    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.index_path = directory / "index.pkl"
        self.vectorizer: TfidfVectorizer | None = None
        self.matrix = None
        self.chunks: list[TextChunk] = []

    def exists(self) -> bool:
        return self.index_path.exists()

    def build(self, chunks: list[TextChunk]) -> None:
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(chunk.text for chunk in chunks)

    def save(self) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        with self.index_path.open("wb") as file:
            pickle.dump(
                {
                    "vectorizer": self.vectorizer,
                    "matrix": self.matrix,
                    "chunks": self.chunks,
                },
                file,
            )

    def load(self) -> None:
        with self.index_path.open("rb") as file:
            data = pickle.load(file)

        self.vectorizer = data["vectorizer"]
        self.matrix = data["matrix"]
        self.chunks = data["chunks"]
