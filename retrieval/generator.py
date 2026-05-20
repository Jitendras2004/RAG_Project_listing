from __future__ import annotations

import os

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors

from retrieval.retriever import RetrievedChunk


def build_rag_prompt(question: str, retrieved: list[RetrievedChunk]) -> str:
    context = "\n\n".join(f"Source: {chunk.source}\n{chunk.text}" for chunk in retrieved)

    return f"""
You are a helpful assistant answering questions from retrieved document context.

Rules:
- Answer only from the context.
- If the context does not contain the answer, say you do not know.
- Keep the answer concise.
- Mention the source names used.

Context:
{context}

Question:
{question}

Answer:
""".strip()


def answer_with_gemini(
    question: str,
    retrieved: list[RetrievedChunk],
    model: str | None = None,
) -> str:
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "paste_your_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add it to a .env file, then run the command again."
        )

    model_name = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
    client = genai.Client(api_key=api_key)
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=build_rag_prompt(question, retrieved),
        )
    except genai_errors.ClientError as error:
        message = str(error)
        if "PERMISSION_DENIED" in message or "403" in message:
            raise RuntimeError(
                "Gemini permission denied. The API key was accepted by the SDK, "
                "but the Google project is not allowed to use the Gemini API. "
                "Create a new key in Google AI Studio or fix access/billing for this project."
            ) from error
        if "RESOURCE_EXHAUSTED" in message or "429" in message:
            raise RuntimeError(
                f"Gemini quota is exhausted for model '{model_name}'. "
                "Check your Google AI Studio quota/billing, wait for the retry window, "
                "or try another model with --model."
            ) from error
        raise RuntimeError(f"Gemini API request failed: {error}") from error
    except httpx.HTTPError as error:
        raise RuntimeError(
            f"Could not connect to Gemini API: {error}. Check your internet connection or proxy settings."
        ) from error
    except Exception as error:
        raise RuntimeError(f"Gemini generation failed: {error}") from error

    return response.text or "Gemini returned an empty response."
