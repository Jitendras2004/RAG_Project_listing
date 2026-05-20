# RAG Project Documentation and Interview Guide

## 1. Project Overview

This project is a learning-focused Retrieval-Augmented Generation, or RAG, application.

The system allows a user to ask questions about a PDF document. It loads the PDF, splits the text into chunks, builds a searchable vector-style index, retrieves the most relevant chunks for a question, and optionally sends those chunks to Gemini to generate a grounded answer.

In simple words:

```text
User question -> retrieve relevant document text -> send context to LLM -> generate answer
```

The sample use case is an employee policy handbook PDF. The user can ask questions such as:

```text
What is this policy about?
How many paid leaves are employees entitled to?
What is the remote work policy?
What are the data security rules?
```

## 2. Problem Statement

Large Language Models are powerful, but they do not automatically know private company documents, PDFs, internal policies, or newly created files. If we ask an LLM about a private PDF directly, it may guess or hallucinate.

This project solves that problem by using RAG.

Instead of expecting the LLM to already know the answer, the application first retrieves relevant text from the PDF and then gives that text to the LLM as context.

## 3. What Is RAG?

RAG stands for Retrieval-Augmented Generation.

It combines two steps:

1. Retrieval

   Find the most relevant information from an external knowledge source, such as PDFs, documents, databases, or websites.

2. Generation

   Use an LLM to generate a natural language answer using the retrieved context.

RAG is useful because it makes answers more grounded, explainable, and connected to real documents.

## 4. Why This Project Is Useful

This project demonstrates the core ideas behind many real-world AI applications:

- Chat with PDF
- Company policy assistant
- HR document assistant
- Legal document search
- Internal knowledge-base chatbot
- Customer support assistant
- Document Q&A system

The same architecture can later be extended to multiple PDFs, web pages, databases, or production vector databases.

## 5. Project Architecture

The project follows this structure:

```text
rag-project/
+-- app.py
+-- requirements.txt
+-- README.md
+-- PROJECT_DOCUMENTATION_AND_INTERVIEW_GUIDE.md
+-- data/
|   +-- policy.pdf
+-- vectordb/
|   +-- index.pkl
+-- ingestion/
|   +-- loader.py
|   +-- chunking.py
|   +-- embeddings.py
+-- retrieval/
    +-- retriever.py
    +-- generator.py
```

High-level architecture:

```text
PDF Document
    |
    v
Document Loader
    |
    v
Text Chunking
    |
    v
TF-IDF Vector Index
    |
    v
Retriever
    |
    v
Relevant Context
    |
    +--> Local Answer
    |
    +--> Gemini LLM Answer
```

## 6. End-To-End Flow

When the user runs:

```powershell
python app.py "What is this policy about?" --llm gemini
```

The project performs these steps:

1. Reads the user question.
2. Loads the PDF from `data/policy.pdf`.
3. Extracts text from the PDF using `pypdf`.
4. Splits the text into smaller chunks.
5. Converts chunks into TF-IDF vectors.
6. Saves the vector index into `vectordb/index.pkl`.
7. Converts the user question into the same vector space.
8. Compares the question vector with document chunk vectors using cosine similarity.
9. Selects the most relevant chunks.
10. Builds a RAG prompt with the retrieved context.
11. Sends the prompt to Gemini if `--llm gemini` is used.
12. Displays the final answer and the retrieved context.

## 7. Main Files And Their Responsibilities

### `app.py`

This is the main entry point of the application.

Responsibilities:

- Parses command-line arguments.
- Decides whether to rebuild the vector index.
- Loads or builds the local vector store.
- Retrieves relevant chunks.
- Chooses between local answer mode and Gemini answer mode.
- Displays the answer and retrieved context using `rich`.

Important CLI options:

```text
--data       Path to PDF or document folder
--vectordb   Folder where vector index is saved
--top-k      Number of chunks to retrieve
--rebuild    Rebuild the vector database
--llm        Choose local or gemini answer mode
--model      Gemini model override
```

### `ingestion/loader.py`

This file handles document loading.

Responsibilities:

- Loads PDF files using `pypdf`.
- Extracts text page by page.
- Supports `.pdf`, `.txt`, and `.md`.
- Stores extracted text with source information.

Important concept:

Each document is represented with:

```python
Document(text="...", source="policy.pdf page 1")
```

This source tracking helps explain where the answer came from.

### `ingestion/chunking.py`

This file handles text chunking.

Responsibilities:

- Splits large document text into smaller chunks.
- Uses word-based chunking.
- Supports overlap between chunks.

Why chunking matters:

LLMs and retrievers work better when text is split into meaningful smaller pieces. Very large chunks may contain too much unrelated information. Very small chunks may lose important context.

Current settings:

```text
chunk_size = 700 words
overlap = 120 words
```

The overlap helps preserve context across chunk boundaries.

### `ingestion/embeddings.py`

This file creates and stores the searchable index.

Responsibilities:

- Uses `TfidfVectorizer` from scikit-learn.
- Converts document chunks into numeric vectors.
- Saves the vectorizer, matrix, and chunks into `vectordb/index.pkl`.
- Loads the saved index for future queries.

Important concept:

Although modern RAG systems often use neural embeddings, this project uses TF-IDF as a simple and explainable retrieval baseline.

### `retrieval/retriever.py`

This file performs retrieval.

Responsibilities:

- Converts the user question into a vector.
- Compares question vector with document chunk vectors.
- Uses cosine similarity to rank chunks.
- Returns the top matching chunks.
- Provides a local fallback answer.

Important concept:

Cosine similarity measures how close two vectors are in meaning or term relevance.

### `retrieval/generator.py`

This file handles Gemini LLM generation.

Responsibilities:

- Loads the Gemini API key from `.env`.
- Builds the RAG prompt.
- Sends retrieved context and question to Gemini.
- Handles Gemini quota, permission, and network errors.
- Returns the generated answer.

Important security point:

The API key is stored in `.env`, and `.env` is ignored by git. This prevents secret leakage.

## 8. Techniques Used

### PDF Text Extraction

Library:

```text
pypdf
```

Used for extracting text from `policy.pdf`.

### Chunking

Technique:

```text
Word-based chunking with overlap
```

Purpose:

- Keeps chunks small enough for retrieval.
- Preserves context between chunks.
- Improves answer grounding.

### TF-IDF Vectorization

Library:

```text
scikit-learn
```

TF-IDF means Term Frequency Inverse Document Frequency.

It gives higher importance to words that are important in a document but not too common everywhere.

Example:

In an employee policy document, words like `remote`, `leave`, `salary`, and `security` may help identify relevant chunks.

### Cosine Similarity

Used to compare:

```text
Question vector vs document chunk vectors
```

The chunks with the highest similarity scores are selected as context.

### Local Vector Store

The vector index is stored locally as:

```text
vectordb/index.pkl
```

This avoids rebuilding the index every time.

### Gemini LLM Integration

Library:

```text
google-genai
```

Gemini is used only after retrieval. It does not receive the full PDF. It receives only the selected chunks.

### Environment Variables

Library:

```text
python-dotenv
```

Used to load:

```text
GEMINI_API_KEY
GEMINI_MODEL
```

from `.env`.

### CLI Interface

The app is run from the terminal using `argparse`.

This makes the project simple, testable, and easy to demonstrate in an interview.

## 9. Why TF-IDF Was Used Instead Of Neural Embeddings

This project is designed as a learning project.

TF-IDF was chosen because:

- It is easy to understand.
- It does not require an embedding API.
- It works offline.
- It makes retrieval explainable.
- It is good for learning the complete RAG flow.

In a production version, TF-IDF could be replaced with:

- Gemini embeddings
- OpenAI embeddings
- Sentence Transformers
- FAISS
- ChromaDB
- Pinecone
- Weaviate

Interview answer:

```text
I intentionally started with TF-IDF because I wanted to understand the retrieval pipeline clearly before hiding it behind a vector database or embedding API. The design is modular, so the retrieval backend can later be replaced with dense embeddings and FAISS or ChromaDB.
```

## 10. How To Run The Project

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Place your PDF:

```text
data/policy.pdf
```

Run local RAG:

```powershell
python app.py "What is this policy about?" --rebuild
```

Run with Gemini:

```powershell
python app.py "What is this policy about?" --llm gemini --rebuild
```

Ask more questions without rebuilding:

```powershell
python app.py "What is the leave policy?" --llm gemini
```

## 11. Example Output Explanation

If the user asks:

```text
What is this policy about?
```

The system retrieves chunks about:

- Working hours
- Leave policy
- Remote work
- Code of conduct
- Salary and bonus
- Laptop and IT policy
- Data security
- Employee benefits

Then the system can answer:

```text
The ABC Tech Solutions Employee Policy Handbook explains company employee policies. It covers working hours, leave policy, remote work, code of conduct, salary and bonus, laptop and IT policy, data security, and employee benefits.
```

The displayed retrieved context proves that the answer is grounded in the PDF.

## 12. Interview Presentation Script

### 30-Second Version

```text
This is a Retrieval-Augmented Generation project that lets users ask questions over a PDF document. I built the complete RAG pipeline: PDF loading, text chunking, TF-IDF indexing, cosine-similarity retrieval, and optional Gemini answer generation. The system retrieves only the most relevant chunks from the document and sends them to Gemini, which helps reduce hallucination and keeps answers grounded in the source document.
```

### 2-Minute Version

```text
My project is a document question-answering system based on RAG. The goal is to answer questions from a PDF, such as an employee policy handbook.

The pipeline starts by loading the PDF using pypdf. Then I split the extracted text into chunks with overlap, because large documents need to be broken down into smaller searchable units. After chunking, I use TF-IDF vectorization from scikit-learn to convert every chunk into a numeric representation.

When a user asks a question, I convert the question into the same vector space and use cosine similarity to retrieve the most relevant chunks. These chunks are then either used to produce a local answer or passed to Gemini with a carefully structured prompt.

I also added practical features like saving the vector index locally, loading API keys from .env, ignoring secrets with .gitignore, and handling Gemini quota or permission errors gracefully. This project helped me understand how real AI document assistants work under the hood.
```

### 5-Minute Walkthrough

1. Start with the problem:

   ```text
   LLMs cannot automatically answer questions from private PDFs unless we provide the document context.
   ```

2. Explain the solution:

   ```text
   I used RAG, where retrieval finds relevant document chunks and generation creates a final answer.
   ```

3. Show the architecture:

   ```text
   PDF -> loader -> chunking -> TF-IDF index -> retriever -> Gemini answer
   ```

4. Explain each module:

   ```text
   loader.py extracts text, chunking.py splits text, embeddings.py builds the index, retriever.py finds relevant chunks, generator.py calls Gemini, and app.py connects everything.
   ```

5. Show a command:

   ```powershell
   python app.py "What is the remote work policy?" --llm gemini
   ```

6. Explain the result:

   ```text
   The answer is generated only from retrieved context, and the app also prints the retrieved chunks for transparency.
   ```

7. End with improvements:

   ```text
   The next version can use dense embeddings, FAISS or ChromaDB, multiple documents, a web UI, and evaluation metrics.
   ```

## 13. Common Interview Questions And Answers

### Q1. What is the main goal of your project?

Answer:

```text
The main goal is to build a RAG-based document question-answering system. It allows users to ask questions about a PDF and receive answers grounded in the document content.
```

### Q2. Why did you use RAG?

Answer:

```text
I used RAG because an LLM alone may not know the contents of private documents. RAG retrieves relevant context from the document first, then gives that context to the LLM so the answer is more accurate and grounded.
```

### Q3. What are the main stages of your pipeline?

Answer:

```text
The main stages are document loading, chunking, indexing, retrieval, prompt construction, and answer generation.
```

### Q4. How does your system retrieve relevant chunks?

Answer:

```text
The system converts all chunks into TF-IDF vectors. It also converts the user question into a TF-IDF vector. Then it uses cosine similarity to find the chunks most similar to the question.
```

### Q5. What is TF-IDF?

Answer:

```text
TF-IDF is a statistical technique that represents text based on important words. It increases the weight of words that are frequent in a document but not common everywhere. This helps identify chunks that are relevant to the question.
```

### Q6. What is cosine similarity?

Answer:

```text
Cosine similarity measures the angle between two vectors. In this project, it tells us how similar the question vector is to each document chunk vector. Higher similarity means the chunk is more relevant.
```

### Q7. Why did you split the PDF into chunks?

Answer:

```text
The full PDF may be too large or contain unrelated information. Chunking allows the retriever to search smaller sections and return only the most relevant context. This improves accuracy and reduces unnecessary tokens sent to the LLM.
```

### Q8. What is chunk overlap and why did you use it?

Answer:

```text
Chunk overlap means some words are repeated between neighboring chunks. It prevents important context from being lost when useful information appears near a chunk boundary.
```

### Q9. How is Gemini used in the project?

Answer:

```text
Gemini is used only after retrieval. The application retrieves the most relevant chunks, builds a prompt containing those chunks and the question, and sends that prompt to Gemini to generate a final answer.
```

### Q10. How do you prevent hallucination?

Answer:

```text
The prompt instructs Gemini to answer only from the retrieved context and say it does not know if the context does not contain the answer. The app also prints the retrieved chunks so the answer can be verified.
```

### Q11. Where do you store the API key?

Answer:

```text
The Gemini API key is stored in a .env file and loaded using python-dotenv. The .env file is ignored by git, so secrets are not uploaded to GitHub.
```

### Q12. What happens if Gemini fails?

Answer:

```text
The app catches common Gemini errors such as quota exhaustion, permission errors, and network failures. If Gemini fails, the app falls back to a local retrieval-based answer instead of crashing.
```

### Q13. What is stored in `vectordb/index.pkl`?

Answer:

```text
It stores the TF-IDF vectorizer, the chunk matrix, and the original chunks. This allows the app to reuse the index without rebuilding it every time.
```

### Q14. Why did you not upload `.env` and `policy.pdf` to GitHub?

Answer:

```text
.env contains a secret API key, so it must not be committed. The PDF may contain private or sample data, so it is also ignored. Instead, the repo includes placeholders and instructions.
```

### Q15. What are the limitations of this project?

Answer:

```text
The current system uses TF-IDF, which is good for keyword-based retrieval but weaker for semantic meaning. It also supports a simple CLI instead of a web UI. For production, I would add dense embeddings, a proper vector database, evaluation metrics, and support for multiple documents.
```

### Q16. How would you improve this project?

Answer:

```text
I would replace TF-IDF with dense embeddings, use FAISS or ChromaDB for scalable vector search, add a Streamlit or FastAPI UI, support multiple documents, add source citations, and build evaluation tests for retrieval accuracy and answer faithfulness.
```

### Q17. What did you learn from building this?

Answer:

```text
I learned how a RAG pipeline works end to end: loading documents, chunking text, building a searchable index, retrieving relevant context, constructing prompts, calling an LLM, handling API failures, and protecting secrets before pushing to GitHub.
```

## 14. Strengths Of This Project

- Complete end-to-end RAG flow.
- Modular folder structure.
- Supports PDF, text, and markdown loading.
- Uses local vector index.
- Supports both local answer mode and Gemini mode.
- Handles API failures gracefully.
- Keeps secrets out of GitHub.
- Prints retrieved context for explainability.
- Easy to extend to production tools.

## 15. Limitations And Honest Discussion

A strong interview answer should include limitations. This shows maturity.

Current limitations:

- TF-IDF is not as semantically powerful as neural embeddings.
- The app currently runs as a CLI, not a web app.
- It does not yet include automated evaluation.
- It does not rerank retrieved chunks.
- It does not support chat history.
- It uses pickle for local storage, which is fine for learning but not ideal for untrusted files.
- It does not yet support scanned PDFs that need OCR.

How to say this in an interview:

```text
I built this as a learning-first version of RAG. I kept TF-IDF because it made the retrieval step transparent. For production, I would replace it with dense embeddings and a vector database, add evaluation, and expose it through an API or UI.
```

## 16. Future Improvements

Possible upgrades:

1. Dense embeddings

   Use Gemini embeddings, Sentence Transformers, or OpenAI embeddings.

2. Vector database

   Store embeddings in FAISS, ChromaDB, Pinecone, or Weaviate.

3. Web interface

   Add Streamlit, Gradio, or FastAPI.

4. Multi-document support

   Upload and query many PDFs at once.

5. Source citations

   Return page numbers and chunk references in the final answer.

6. Evaluation

   Add tests for retrieval quality, answer correctness, and hallucination.

7. OCR support

   Add OCR for scanned PDFs.

8. Better chunking

   Use sentence-aware or heading-aware chunking.

9. Reranking

   Add a reranker to improve retrieved context quality.

10. Chat memory

   Support multi-turn conversations over documents.

## 17. Best Way To Demonstrate The Project

Use this sequence:

1. Open the GitHub repo.
2. Show the folder structure.
3. Explain `data/policy.pdf` as the knowledge source.
4. Run local mode:

   ```powershell
   python app.py "What is this policy about?" --rebuild
   ```

5. Explain the retrieved chunks printed below the answer.
6. Run a specific question:

   ```powershell
   python app.py "How many annual paid leaves are allowed?"
   ```

7. Run Gemini mode:

   ```powershell
   python app.py "What is the remote work policy?" --llm gemini
   ```

8. Explain that Gemini only receives retrieved context, not the entire PDF.
9. Mention security:

   ```text
   API keys are stored in .env and ignored by git.
   ```

10. End with future improvements.

## 18. One-Minute Final Interview Pitch

```text
This project is a RAG-based PDF question-answering system. I built it to understand how modern document AI assistants work. The app loads a PDF, extracts text, chunks it with overlap, builds a TF-IDF vector index, retrieves the most relevant chunks using cosine similarity, and optionally sends those chunks to Gemini for answer generation.

The project is modular, with separate files for loading, chunking, indexing, retrieval, and generation. I also added practical engineering features like local vector storage, environment-based API key management, git ignore rules for secrets, and graceful fallback when Gemini quota or permission errors occur.

The biggest learning was understanding that RAG is not just calling an LLM. The quality of the answer depends heavily on document preprocessing, chunking, retrieval, prompt construction, and error handling.
```

## 19. Key Concepts Cheat Sheet

```text
RAG:
Retrieval-Augmented Generation. Retrieve context first, generate answer second.

Chunking:
Breaking long documents into smaller searchable text parts.

Overlap:
Repeating some text between chunks to avoid losing context.

TF-IDF:
A text representation technique based on word importance.

Vector:
A numeric representation of text.

Cosine similarity:
A way to measure similarity between vectors.

Retriever:
The part that finds relevant chunks for a question.

Generator:
The LLM that turns retrieved context into a natural answer.

Grounding:
Making the LLM answer based on source documents.

Hallucination:
When an LLM generates unsupported or false information.

Vector database:
A database optimized for storing and searching vectors.
```

## 20. What To Say If Gemini API Does Not Work During Demo

Sometimes Gemini may fail because of quota, billing, permission, or internet issues.

Say this:

```text
The RAG pipeline has two parts: retrieval and generation. Even if Gemini is unavailable because of API quota or permission issues, the retrieval pipeline still works and returns grounded context. I added fallback handling so the application remains usable instead of crashing.
```

This is actually a positive point because it shows you handled real-world API failure cases.

## 21. GitHub And Security Notes

The GitHub repo should include:

- Source code
- README
- Requirements file
- `.env.example`
- Folder placeholders
- Documentation

The GitHub repo should not include:

- `.env`
- API keys
- Virtual environment
- Private PDFs
- Generated vector index files

This project follows that practice using `.gitignore`.

## 22. Short Answers For Rapid Interview Questions

What is your project?

```text
A RAG-based PDF question-answering system with optional Gemini generation.
```

What problem does it solve?

```text
It allows users to ask questions over private documents without relying only on the LLM's training data.
```

What is the main technique?

```text
Retrieval-Augmented Generation using TF-IDF retrieval and Gemini generation.
```

What did you use for retrieval?

```text
TF-IDF vectors with cosine similarity.
```

What did you use for generation?

```text
Gemini through the google-genai Python SDK.
```

How do you protect the API key?

```text
I store it in .env and ignore that file in git.
```

How can it be improved?

```text
By adding dense embeddings, FAISS or ChromaDB, a web UI, multi-document support, and evaluation metrics.
```

