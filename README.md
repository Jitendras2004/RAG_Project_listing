# RAG Learning Project

This project follows a simple RAG structure:

```text
rag-project/
+-- app.py
+-- requirements.txt
+-- data/
|   +-- policy.pdf
+-- vectordb/
+-- ingestion/
|   +-- loader.py
|   +-- chunking.py
|   +-- embeddings.py
+-- retrieval/
    +-- retriever.py
    +-- generator.py
```

It uses a local TF-IDF vector store for retrieval, then can either print a local answer or send the retrieved context to Gemini for generation.

## Setup

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Gemini API Key

This project includes a starter `.env` file. Put your real Gemini key there:

```text
GEMINI_API_KEY=your_real_key_here
GEMINI_MODEL=gemini-2.5-flash-lite
```

`gemini-2.5-flash-lite` is a good starter model because it is designed for low-cost, high-throughput use. If your Google AI Studio project has no quota for a model, the app will show the Gemini error and fall back to the local retrieval answer.

Common Gemini errors:

- `429 RESOURCE_EXHAUSTED`: your project has no quota left for that model, or the free-tier limit is zero. Check AI Studio rate limits or try another model.
- `403 PERMISSION_DENIED`: the project behind the key is not allowed to use Gemini. Create a fresh key in Google AI Studio or fix project access/billing.

## Add Your Document

Place your PDF here:

```text
data/policy.pdf
```

## Run

```powershell
python app.py "What is this policy about?" --rebuild
```

Use Gemini for the answer:

```powershell
python app.py "What is this policy about?" --llm gemini --rebuild
```

After the first run, the vector database is saved in `vectordb/index.pkl`. You can ask more questions without rebuilding:

```powershell
python app.py "Who does the policy apply to?" --llm gemini
```

## How To Learn From This Project

Read the files in this order:

1. `ingestion/loader.py`
2. `ingestion/chunking.py`
3. `ingestion/embeddings.py`
4. `retrieval/retriever.py`
5. `retrieval/generator.py`
6. `app.py`

The important RAG idea is that Gemini only receives the chunks returned by retrieval, not the entire PDF.

## Interview Documentation

For a complete explanation of the project, architecture, techniques, and interview Q&A, read:

```text
PROJECT_DOCUMENTATION_AND_INTERVIEW_GUIDE.md
```
