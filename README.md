# RAG_LIVE

A command-line PDF question-answering project using retrieval-augmented generation (RAG). It loads `askrag.pdf`, splits its text into overlapping chunks, stores embeddings in Qdrant, and uses Groq to answer questions from the retrieved context.

## How it works

1. `main.py` reads the PDF with LangChain's `PyPDFLoader`.
2. The document is split into 1,000-character chunks with 500-character overlap.
3. `sentence-transformers/all-MiniLM-L6-v2` creates embeddings.
4. The chunks and embeddings are saved in the Qdrant collection `Hexa_RAG`.
5. `chat.py` searches that collection for relevant chunks and sends them with your question to the Groq chat API.

## Requirements

- Python 3.10 or newer
- Docker, to run Qdrant locally
- A Groq API key

## Setup

Open PowerShell in the project directory and create a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start Qdrant on its default HTTP port:

```powershell
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

Create a `.env` file in the project directory with your Groq API key:

```dotenv
GROQ_API=your_groq_api_key
```

The `.env` file is ignored by Git. Keep your API key private and do not commit it.

## Usage

First, index the PDF (run this again when you want to rebuild the collection):

```powershell
python main.py
```

Then start the interactive question-answering loop:

```powershell
python chat.py
```

Type a question at the prompt. Enter `q`, `quit`, or `exit` to stop.

## Configuration

- PDF path: `askrag.pdf` beside `main.py`
- Qdrant URL: `http://localhost:6333/`
- Qdrant collection: `Hexa_RAG`
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Chunk size and overlap: 1,000 and 500 characters
- Groq model: `openai/gpt-oss-120b`

Both scripts currently use these settings directly in code. Start Qdrant before running either script; run `main.py` before `chat.py` so the collection exists.
