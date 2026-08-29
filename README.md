# AI Support Agent

## Overview

AI Support Agent is a portfolio project for a grounded IT-support assistant. It accepts a small internal knowledge base, finds semantically relevant passages, and uses them to answer support questions with visible sources.

The project runs locally by default. A configured OpenAI API key optionally adds generated answers through the Responses API; the key is never stored in Git.

## Goal

The agent is designed to answer recurring technical questions consistently, using an organisation's own support documents rather than making unsupported claims. It exposes a REST API and a Streamlit interface, and its modular design leaves room for additional tools and providers.

## Features

- Upload and index UTF-8 `.md`, `.txt`, and text-based `.pdf` support documents.
- Create local document embeddings and persist them in Chroma.
- Retrieve relevant text chunks for every knowledge-base question (RAG).
- Generate grounded answers with the optional OpenAI Responses API.
- Show source files, chunk numbers, similarity scores, and used capabilities.
- Provide a safe local system-information tool for simple diagnostics.
- Offer REST endpoints, interactive API documentation, and a Streamlit UI.
- Include Docker support and automated tests.

## Architecture

```text
Streamlit UI ──HTTP──> FastAPI ──> SupportAgent
                                  ├── SystemInformationTool
                                  ├── ChromaStore (local embeddings + vector search)
                                  └── OpenAIAnswerGenerator (optional)
                                           │
Documents ──> DocumentIngestor ───────────┘
```

**RAG** means *Retrieval-Augmented Generation*: first retrieve relevant content from the knowledge base, then use that content as context for the answer. An **embedding** is a numeric representation of text meaning. A **vector database** compares those representations to find semantically similar text.

## Technology Stack

- Python 3.13
- FastAPI and Uvicorn
- Streamlit
- Chroma (local vector database and embeddings)
- OpenAI Python SDK / Responses API (optional LLM)
- Pytest
- Docker and Docker Compose
- Git and GitHub

## Quick Start

From the project directory:

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

To enable generated answers, edit the local `.env` file and add your own key:

```dotenv
OPENAI_API_KEY=your_key_here
```

Do not put this key in source code, a commit, or a shared screenshot. Without a key, retrieval and source display work normally, but the agent returns the best matching excerpt instead of a generated response.

Start the API in the first terminal:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload
```

Open the interactive API documentation at <http://127.0.0.1:8000/docs>.

Start the UI in a second terminal:

```bash
source .venv/bin/activate
streamlit run streamlit_app.py
```

The first document-indexing operation can download Chroma's local embedding model. This creates local vector-database files in `data/vector_db/`, which are intentionally ignored by Git because they can contain derived internal content.

## REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Service health check |
| `POST` | `/api/v1/documents` | Upload and index a `.md`, `.txt`, or `.pdf` file |
| `POST` | `/api/v1/documents/reindex` | Index supported files in `data/documents/` |
| `GET` | `/api/v1/documents` | List indexed source documents |
| `POST` | `/api/v1/ask` | Ask a grounded support question |

Example question:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"How do I reset the VPN connection?"}'
```

## Testing

Run the tests with:

```bash
source .venv/bin/activate
pytest
```

The tests cover text chunking, agent orchestration, the local diagnostic tool, and core API validation without requiring an API key or a model download.

## Evaluation

Retrieval quality is measured with a small, versioned evaluation set. Each case states a question and the source document that should be retrieved. Run the evaluation after changing chunk sizes, the embedding model, or knowledge-base content:

```bash
source .venv/bin/activate
python scripts/evaluate_retrieval.py
```

The script indexes the sample documents, then reports **hit@k**: the share of questions for which the expected source appears among the top `k` retrieved chunks.

## Docker

First create `.env` from `.env.example`; Docker Compose reads that local file.

```bash
docker compose up --build
```

The API is then available at <http://127.0.0.1:8000>. The `data/` folder is mounted into the container so uploaded documents and vector data survive a container restart.

## Project Structure

```text
app/
├── agent/       # Agent workflow and optional LLM provider
├── api/         # FastAPI routes and dependency factories
├── core/        # Typed configuration
├── models/      # Request and response schemas
├── rag/         # Chunking, ingestion, and Chroma vector storage
└── tools/       # Safe local agent tools
data/
├── documents/   # Local source documents
├── processed/   # Reserved for later processing outputs
└── vector_db/   # Runtime Chroma data (ignored by Git)
tests/           # Automated tests
streamlit_app.py # Browser interface
```

## Development Status

**Phase 1 – Functional portfolio baseline**

The project now has a working RAG pipeline, API, interface, tests, and Docker configuration. Useful next additions are document formats such as PDF, user authentication, observability, evaluation datasets, and production deployment.
