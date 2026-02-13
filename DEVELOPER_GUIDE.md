# Developer Guide — Micro RAG

A step-by-step guide to set up and run the Minimal RAG system locally.

---

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ | Runtime |
| Ollama | latest | Local LLM & embeddings |
| Git | any | Version control |

---

## Step 1 — Clone the Repository

```bash
git clone https://github.com/DSSomani/micro_rag.git
cd micro_rag
```

---

## Step 2 — Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

---

## Step 3 — Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- `chromadb` — vector database
- `requests` — HTTP client for Ollama API
- `flask` — web UI server

---

## Step 4 — Install & Start Ollama

Download Ollama from [ollama.ai](https://ollama.ai) or install via Homebrew:

```bash
brew install ollama
```

Start the Ollama service:

```bash
ollama serve
```

Pull the required models:

```bash
ollama pull nomic-embed-text     # embeddings
ollama pull llama3.2             # answering (or your preferred model)
```

Verify models are available:

```bash
ollama list
```

---

## Step 5 — Add Documents

Place your `.txt` and `.md` files in the `data/` folder:

```bash
cp ~/my-notes/*.md data/
cp ~/my-docs/*.txt data/
```

---

## Step 6 — Run (CLI Mode)

### Ingest documents

```bash
python ingest.py
```

Expected output:
```
🚀 Starting ingestion...
✓ Loaded 3 files
✓ Created 9 chunks
⏳ Creating embeddings and storing in ChromaDB...
✅ Successfully ingested 9 chunks into ChromaDB
📁 Database stored at: ./chroma_db
```

### Chat via terminal

```bash
python chat.py
```

---

## Step 7 — Run (Web UI Mode)

```bash
python app.py
```

Open **http://localhost:5000** in your browser. You can:
- Upload files via drag & drop
- Chat with your documents
- View sources used for each answer

---

## Project Structure

```
micro_rag/
├── data/                ← your .txt and .md files
├── chroma_db/           ← vector database (auto-created)
├── templates/
│   └── index.html       ← web UI frontend
├── app.py               ← Flask web server
├── ingest.py            ← document ingestion pipeline
├── chat.py              ← CLI chat interface
├── test_rag.py          ← retrieval test script
├── requirements.txt     ← Python dependencies
├── DEVELOPER_GUIDE.md   ← this file
├── PRODUCT.md           ← product overview
└── README.md            ← project readme
```

---

## Configuration

All configuration is at the top of each file. Key settings:

### ingest.py
| Variable | Default | Description |
|----------|---------|-------------|
| `DATA_FOLDER` | `"data"` | Folder to read files from |
| `CHUNK_SIZE` | `500` | Characters per chunk |
| `CHUNK_OVERLAP` | `50` | Overlap between chunks |
| `EMBED_MODEL` | `"nomic-embed-text"` | Ollama embedding model |

### chat.py / app.py
| Variable | Default | Description |
|----------|---------|-------------|
| `TOP_K` | `9` | Number of chunks to retrieve |
| `OLLAMA_MODEL` | `"glm-5:cloud"` | LLM model for answering |
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Ollama API endpoint |

> **Tip:** Change `OLLAMA_MODEL` to any model you have installed (`llama3.2`, `mistral`, `qwen2.5-coder`, etc.)

---

## Troubleshooting

### "Ollama API error: 404"
The model isn't pulled yet. Run:
```bash
ollama pull <model-name>
```

### "No files found in data/ folder"
Add `.txt` or `.md` files to the `data/` directory before ingesting.

### "Failed to send telemetry event"
Harmless warning from ChromaDB. Does not affect functionality.

### ChromaDB pydantic errors
If you see `BaseSettings has been moved` errors, ensure you have the correct pydantic version:
```bash
pip install 'pydantic<2.0'
```

---

## Adding New Models

1. Pull any Ollama model:
   ```bash
   ollama pull mistral
   ```
2. Update `OLLAMA_MODEL` in `chat.py` or `app.py`:
   ```python
   OLLAMA_MODEL = "mistral"
   ```
3. Restart the app.

---

## Running Tests

Verify retrieval is working without needing Ollama's LLM:

```bash
python test_rag.py
```

This queries ChromaDB directly and shows the retrieved chunks.
