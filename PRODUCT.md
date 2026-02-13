# Micro RAG — Product Overview

## What is Micro RAG?

Micro RAG is a lightweight, privacy-first **Retrieval-Augmented Generation** system that lets you chat with your local documents. Upload `.txt` or `.md` files, and ask natural language questions — the system retrieves relevant content and generates accurate answers using a local AI model.

**Everything runs on your machine. No data leaves your computer.**

---

## Why Micro RAG?

| Problem | Micro RAG Solution |
|---------|-------------------|
| ChatGPT doesn't know your private docs | Upload and query your own files locally |
| Cloud RAG tools are complex & expensive | Single `pip install`, zero cost |
| Enterprise tools need infrastructure | Runs on a laptop, no servers needed |
| Privacy concerns with cloud AI | 100% offline — Ollama runs locally |

---

## Key Features

### 📤 Upload & Ingest
- Drag-and-drop `.txt` and `.md` files via the web UI
- Or place files in the `data/` folder and run the CLI ingester
- Documents are automatically chunked and embedded

### 🔍 Smart Retrieval
- Semantic search powered by `nomic-embed-text` embeddings
- ChromaDB vector database for fast similarity matching
- Retrieves the most relevant chunks across all your documents

### 💬 Natural Language Chat
- Ask questions in plain English
- AI generates answers grounded in your actual documents
- Source files are cited with every response

### 🖥️ Two Interfaces
- **Web UI** — Modern, dark-themed ChatGPT-style interface at `localhost:5000`
- **CLI** — Terminal-based chat for quick use

### 🔒 Fully Private
- Ollama runs AI models 100% locally
- ChromaDB stores vectors on disk
- No API keys, no cloud services, no telemetry

---

## How It Works

```
┌──────────────┐
│  Your Files   │   .txt, .md documents
│  (data/)      │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Chunk Text   │   Split into 500-char overlapping pieces
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Embed        │   nomic-embed-text via Ollama
│  (Ollama)     │   Converts text → vector
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Store        │   ChromaDB vector database
│  (ChromaDB)   │   Persisted to disk
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  User Asks    │   "What are the login test cases?"
│  a Question   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Retrieve     │   Find top matching chunks
│  Top Chunks   │   via semantic similarity
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Generate     │   LLM answers using retrieved
│  Answer       │   context (llama3 / glm-5 / etc.)
└──────────────┘
```

---

## Tech Stack

| Component | Technology | Role |
|-----------|-----------|------|
| Embeddings | `nomic-embed-text` (Ollama) | Convert text to vectors |
| LLM | `llama3.2` / `glm-5` (Ollama) | Generate answers |
| Vector DB | ChromaDB | Store & search embeddings |
| Backend | Flask (Python) | API server |
| Frontend | HTML / CSS / JS | Web chat interface |
| CLI | Pure Python | Terminal chat |

---

## Supported File Types

| Format | Extension | Status |
|--------|-----------|--------|
| Plain Text | `.txt` | ✅ Supported |
| Markdown | `.md` | ✅ Supported |
| PDF | `.pdf` | 🔜 Planned |
| Word | `.docx` | 🔜 Planned |

---

## Use Cases

- **QA Engineers** — Upload test case documents, query specific test scenarios
- **Developers** — Chat with project documentation and READMEs
- **Students** — Upload lecture notes, ask study questions
- **Researchers** — Query across multiple papers and notes
- **Anyone** — Turn any text documents into a searchable, conversational knowledge base

---

## Limitations

- **File types:** Currently supports `.txt` and `.md` only
- **Context window:** Large documents are chunked; very long answers may miss cross-document connections
- **Speed:** Depends on your hardware and Ollama model size
- **No authentication:** Web UI is designed for local use only

---

## Roadmap

- [ ] PDF and DOCX support
- [ ] Conversation history / memory
- [ ] Per-file chat sessions
- [ ] Chunk size auto-tuning
- [ ] Export chat as markdown
- [ ] Docker deployment

---

## License

Open source. Built for learning and local productivity.
