from __future__ import annotations

import argparse
from pathlib import Path

from rich.console import Console
from rich.panel import Panel

from ingestion.chunking import chunk_documents
from ingestion.embeddings import LocalVectorStore
from ingestion.loader import load_documents
from retrieval.generator import answer_with_gemini
from retrieval.retriever import answer_locally, retrieve_context


console = Console()


def clean_display_text(text: str) -> str:
    text = text.replace("\u25a0", "Rs.")
    return text.encode("cp1252", errors="replace").decode("cp1252")


def build_index(data_path: Path, vector_db_path: Path) -> LocalVectorStore:
    documents = load_documents(data_path)
    chunks = chunk_documents(documents)

    if not chunks:
        raise SystemExit(f"No text chunks found in {data_path.resolve()}")

    vector_store = LocalVectorStore(vector_db_path)
    vector_store.build(chunks)
    vector_store.save()
    return vector_store


def load_or_build_index(data_path: Path, vector_db_path: Path, rebuild: bool) -> LocalVectorStore:
    vector_store = LocalVectorStore(vector_db_path)
    if not rebuild and vector_store.exists():
        vector_store.load()
        return vector_store

    return build_index(data_path, vector_db_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask questions over a PDF using a simple RAG pipeline.")
    parser.add_argument("question", nargs="?", help="Question to ask the document")
    parser.add_argument("--data", default="data/policy.pdf", help="Path to your source PDF or data folder")
    parser.add_argument("--vectordb", default="vectordb", help="Folder where the local vector index is stored")
    parser.add_argument("--top-k", type=int, default=3, help="Number of chunks to retrieve")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild the vector database")
    parser.add_argument(
        "--llm",
        choices=("local", "gemini"),
        default="local",
        help="Answer with local retrieval text or Gemini",
    )
    parser.add_argument("--model", default=None, help="Gemini model name; defaults to GEMINI_MODEL in .env")
    args = parser.parse_args()

    question = args.question or console.input("[bold]Ask a question:[/bold] ")
    data_path = Path(args.data)
    vector_db_path = Path(args.vectordb)

    vector_store = load_or_build_index(data_path, vector_db_path, args.rebuild)
    retrieved = retrieve_context(vector_store, question, top_k=args.top_k)
    answer = answer_locally(question, retrieved)

    if args.llm == "gemini":
        try:
            answer = answer_with_gemini(question, retrieved, model=args.model)
        except RuntimeError as error:
            answer = (
                f"{error}\n\n"
                "Falling back to the local retrieval answer:\n\n"
                f"{answer}"
            )

    console.print(Panel(clean_display_text(answer), title="Answer", border_style="green"))
    console.print("\n[bold]Retrieved context[/bold]")
    for chunk in retrieved:
        console.print(
            Panel(
                clean_display_text(chunk.text),
                title=f"{chunk.source} | score {chunk.score:.3f}",
                border_style="blue",
            )
        )


if __name__ == "__main__":
    main()
