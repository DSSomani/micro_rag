# Minimal RAG System

A simple, no-frills RAG (Retrieval-Augmented Generation) system using Ollama and ChromaDB.

## Architecture

```
Local Folder (.txt/.md files)
   ↓
Read & Chunk text
   ↓
Create embeddings (nomic-embed-text via Ollama)
   ↓
Store in ChromaDB
   ↓
User Question → Retrieve top chunks → Send to Ollama → Answer
```

## Models Used

- **llama3** → for answering questions
- **nomic-embed-text** → for embeddings

## Project Structure

```
micro_rag/
│
├── data/              ← put your .txt and .md files here
├── ingest.py          ← load & embed files
├── chat.py            ← ask questions
└── chroma_db/         ← vector database (auto-created)
```

## Prerequisites

1. **Install Ollama**
   ```bash
   # Download from https://ollama.ai
   # Or on macOS:
   brew install ollama
   ```

2. **Pull required models**
   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```

3. **Install Python dependencies**
   ```bash
   pip install chromadb requests
   ```

## Usage

### 1. Add your documents
Place your `.txt` and `.md` files in the `data/` folder.

### 2. Ingest documents
```bash
python ingest.py
```

This will:
- Read all .txt and .md files from `data/`
- Chunk them into 500-character pieces
- Create embeddings using `nomic-embed-text`
- Store them in ChromaDB

### 3. Ask questions
```bash
python chat.py
```

Then type your questions! The system will:
- Search for relevant chunks
- Send them to `llama3` with your question
- Return the answer

## Example

```bash
$ python chat.py
🤖 Minimal RAG Chat
==================================================
✓ Connected to ChromaDB (42 chunks loaded)

Type your questions (or 'quit' to exit)

You: What is the main topic discussed?
🔍 Searching...
📚 Sources: document.txt
💭 Thinking...
