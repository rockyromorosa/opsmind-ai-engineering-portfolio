# OpsMind AI — Python RAG Knowledge Assistant

**Independent AI application engineering project** | Python · FastAPI · OpenAI API · Embeddings · RAG · REST · Testing · Docker

A runnable, read-only **retrieval-augmented generation (RAG)** application for answering questions about **fictional eCommerce operations** with visible supporting records. Built as an original portfolio project; does not use former employer code or real customer data.

> **Feature status:** The application and offline tests run without any API key. True embedding-based retrieval and LLM-generated answers are **implemented but require a valid OpenAI API key**, which has not been exercised in this repository's offline tests. Without a key, the application clearly labels its keyword-based retrieval and reference-only responses. This is a completed **portfolio-scale demonstration**, not a production-deployed enterprise AI product.

## Features

- FastAPI REST service: `/api/ask`, `/api/documents`, `/api/health` and interactive `/docs`.
- Input validation with Pydantic and typed API responses.
- Search modes: **keyword** retrieval offline, and **semantic embedding** retrieval when an OpenAI key is configured.
- Answer generation via the OpenAI Responses API, with source-ID citations validated against retrieved documents.
- Graceful, clearly labeled fallback if model or embedding APIs are unavailable.
- Synthetic orders, inventory, refunds, products, policies, and procedures.
- Local embedding index cache (excluded from GitHub) to reduce repeat embedding requests.
- Lightweight responsive frontend, read-only with no transaction endpoints.
- Offline evaluation fixtures, unit/integration tests, Dockerfile and GitHub Actions CI.

## Demo / architecture

```mermaid
flowchart TD
    A[Browser UI] --> B[FastAPI POST /api/ask]
    B --> C{AI key configured?}
    C -- No --> D[Keyword retrieval]
    C -- Yes --> E[OpenAI embeddings / cosine similarity]
    E --> F[Retrieved fictional source records]
    D --> F
    F --> G{Model configured?}
    G -- No --> H[Reference-only answer with sources]
    G -- Yes --> I[OpenAI Responses API / citations]
    I --> J[Validate source IDs]
    J --> K[AI answer + sources]
    H --> L[Browser output]
    K --> L
```

## Quick start on Windows

1. Install Python **3.11+** and confirm `py --version` works in Command Prompt.
2. Extract this project. Double-click **`START_WINDOWS.bat`**.
3. Open **http://127.0.0.1:8000** in your browser.
4. Visit **http://127.0.0.1:8000/docs** to interact with the API.
5. Try: **Why is order ORD-1048 on hold?**

Alternatively:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## Enable AI answers and semantic retrieval (optional)

Set **your own** OpenAI API key in your local shell before starting. The API is charged separately from ChatGPT plans. Do not share or commit credentials.

```powershell
$env:OPENAI_API_KEY="YOUR_KEY_FROM_API_PLATFORM"
$env:OPENAI_MODEL="gpt-4.1-mini"
$env:OPENAI_EMBEDDING_MODEL="text-embedding-3-small"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In AI mode, OpsMind sends fictional record text and user questions to the selected API. **Never supply real private customer/employer data.** If the API is unavailable, the response explicitly identifies its fallback mode. Source-ID validation checks the cited record IDs, **not** factual truthfulness; AI outputs can still be inaccurate.

## Example request

```bash
curl -X POST http://127.0.0.1:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Why is order ORD-1048 on hold?","retrieval":"keyword"}'
```

With no key, the response has `mode: "reference_only"`, `retrieval: "keyword"`, and sources such as `ORDER-1048`. With a configured key and working AI service it can return `mode: "ai_generated"` and `retrieval: "semantic"`.

## Testing and offline evaluation

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m app.evaluation
```

Evaluation measures retrieval top-1 accuracy and top-3 recall over a small **synthetic** question set; it does not establish AI answer quality or production performance. External calls are **mocked** in tests (no API key required).

## Run with Docker

```bash
docker build -t opsmind-ai .
docker run --rm -p 8000:8000 opsmind-ai
```

For model-enabled Docker runs, supply `OPENAI_API_KEY` at runtime through your deployment secret manager; never bake credentials into an image.

## Learning guide — what every file does

| File | What you should be able to explain |
| --- | --- |
| `app/main.py` | Defines REST endpoints, validates requests and orchestrates retrieval and generation. |
| `app/retrieval.py` | Ranks fictional records by keyword matches when offline. |
| `app/semantic.py` | Calls the embeddings API, caches document vectors and ranks cosine similarity. |
| `app/llm.py` | Prompts the LLM with retrieved context and validates cited source IDs. |
| `app/evaluation.py` | Checks retrieval performance on known-answer sample questions. |
| `data/knowledge_base.json` | Synthetic support knowledge used for all examples. |
| `tests/` | Automated behavioral and mocked external-service tests. |
| `static/` | Browser interface, questions, and rendered answers with references. |

## Interview questions you should practice

1. **What is RAG?** Retrieval of relevant records *before* sending context to an LLM, to ground the response.
2. **How does REST work?** Browser sends JSON to `POST /api/ask`; FastAPI validates, processes, and returns JSON.
3. **Keyword vs semantic search?** Keywords score matching terms; embeddings compare numerical vectors representing text, using cosine similarity.
4. **What happens without an API key?** Local keyword retrieval still runs; output is explicitly labeled not AI-generated.
5. **What did you test?** API validation, fallback behavior, retrieval benchmark, vector math and mocked LLM citations.
6. **Is it production ready?** No: it needs stronger authentication, rate limiting, abuse protections, model-quality evaluation, monitoring, and real-world security review.

## Next improvements

- Broader evaluation dataset with answer faithfulness/hallucination assessment.
- File/document ingestion with chunking and indexing.
- Authenticated accounts, usage limits and observability for hosted deployments.
- Controlled business-tool integration with human-approved actions.

**Disclaimer:** Portfolio project uses entirely fictional data. It never reads or modifies real orders, payments, inventory, or employer infrastructure.
