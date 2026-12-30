# Async Document RAG Microservice (`qdrant-groq-rag-api`)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Async%20Queue-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Qdrant](https://img.shields.io/badge/Vector%20DB-Qdrant-DC244C?style=flat-square)](https://qdrant.tech/)
[![License: MIT](https://img.shields.io/badge/License-MIT-059669?style=flat-square)](LICENSE)

Asynchronous PDF Retrieval-Augmented Generation (RAG) API and CLI powered by **FastAPI**, **Valkey / Redis Queue (RQ)** background workers, **Qdrant**, **HuggingFace embeddings (`all-MiniLM-L6-v2`)**, and **Groq LLM inference (`qwen/qwen3.8-27b`)**.

Decouples slow embedding search and LLM generation from HTTP request threads so clients get an immediate `job_id` and poll cleanly for grounded, page-cited answers.

---

## Architecture & Request Flow

```mermaid
flowchart LR
    subgraph Ingestion ["1. Ingestion Pipeline (main.py)"]
        PDF["askrag.pdf"] --> SPL["RecursiveCharacterTextSplitter (1000 / 500 overlap)"]
        SPL --> EMB1["all-MiniLM-L6-v2 Embeddings"]
        EMB1 --> QDR[("Qdrant (rag_collection :6333)")]
    end

    subgraph Runtime ["2. Async Query API (server.py + worker.py)"]
        CLI["Client"] -->|"GET /chat?query=..."| API["FastAPI (server.py)"]
        API -->|"Enqueue Job"| RQ[("Valkey / Redis Queue (:6379)")]
        API -->|"200 {status: queued, job_id}"| CLI
        RQ --> WRK["RQ Worker (worker.py)"]
        WRK -->|"Similarity Search"| QDR
        QDR -->|"Top-K Chunks + page_label"| WRK
        WRK -->|"Grounded Prompt"| GRQ["Groq LLM (qwen/qwen3.8-27b)"]
        GRQ -->|"Cited Answer"| RQ
        CLI -->|"GET /job-status?job_id=..."| API
    end
```

---

## Repository Structure

```text
qdrant-groq-rag-api/
├── main.py                # PDF ingestion, chunking (1000/500), embedding & Qdrant indexing
├── server.py              # FastAPI server exposing /, /chat, and /job-status
├── rq_client.py           # Valkey / Redis Queue client setup
├── worker.py              # Background RQ worker executing RAG retrieval + Groq completion
├── chat.py                # Direct CLI querying interface
├── docker-compose.yaml    # Local Valkey/Redis broker (:6379)
├── requirements.txt       # Python dependencies
└── askrag.pdf             # Sample source document
```

---

## API Reference

| Method & Path | Query Param | Response | Purpose |
| :--- | :--- | :--- | :--- |
| `GET /` | — | `{"status": "Server is up and running"}` | Health check |
| `GET /chat` | `query` (string, required) | `{"status": "queued", "job_id": "<id>"}` | Enqueue background RAG query |
| `GET /job-status` | `job_id` (string, required) | `{"status": "<state>", "result": "<answer>"}` | Poll worker status and grounded answer |

---

## Quick Start

### 1. Environment & Infrastructure
```bash
git clone https://github.com/HP04Harsh/qdrant-groq-rag-api.git
cd qdrant-groq-rag-api

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install fastapi uvicorn rq redis

# Configure API key
echo "GROQ_API=your_groq_api_key_here" > .env

# Start Valkey (Redis-compatible queue broker)
docker compose up -d

# Start Qdrant vector database
docker run -d -p 6333:6333 qdrant/qdrant
```

### 2. Index the PDF
```bash
python main.py
```

### 3. Run the Worker & API Server
```bash
# Terminal 1 — Background RQ worker
rq worker

# Terminal 2 — FastAPI server
uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Query the API
```bash
# Enqueue a query
curl "http://localhost:8000/chat?query=Summarize+the+key+concepts"

# Poll result
curl "http://localhost:8000/job-status?job_id=<YOUR_JOB_ID>"
```

---

## License

Released under the [MIT License](LICENSE).