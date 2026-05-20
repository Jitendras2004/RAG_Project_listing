from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


@dataclass(frozen=True)
class Document:
    text: str
    source: str


def load_pdf(path: Path) -> list[Document]:
    reader = PdfReader(str(path))
    documents: list[Document] = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            documents.append(Document(text=text, source=f"{path.name} page {page_number}"))

    return documents


def load_text_file(path: Path) -> list[Document]:
    text = path.read_text(encoding="utf-8")
    return [Document(text=text, source=path.name)] if text.strip() else []


def load_file(path: Path) -> list[Document]:
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return load_pdf(path)
    if suffix in {".txt", ".md"}:
        return load_text_file(path)

    return []


def load_documents(path: Path) -> list[Document]:
    if path.is_file():
        return load_file(path)

    if path.is_dir():
        documents: list[Document] = []
        for file_path in sorted(path.iterdir()):
            if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                documents.extend(load_file(file_path))
        return documents

    raise FileNotFoundError(
        f"Could not find {path}. Add your PDF at data/policy.pdf or pass --data with another path."
    )
