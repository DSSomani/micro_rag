#!/usr/bin/env python3
"""
Web UI for Minimal RAG System
Upload files and chat with them — like ChatGPT
"""
import os
import uuid
import chromadb
from chromadb.utils import embedding_functions
import requests
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename

# ── Configuration ──────────────────────────────────────────────
UPLOAD_FOLDER = "data"
ALLOWED_EXTENSIONS = {"txt", "md"}
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
COLLECTION_NAME = "documents"
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
OLLAMA_MODEL = "glm-5:cloud"  # change to your model
EMBED_MODEL = "nomic-embed-text"
TOP_K = 9

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ── Ollama Embeddings ─────────────────────────────────────────
class OllamaEmbeddings(embedding_functions.EmbeddingFunction):
    def __call__(self, texts):
        embeddings = []
        for text in texts:
            resp = requests.post(
                OLLAMA_EMBED_URL,
                json={"model": EMBED_MODEL, "prompt": text},
            )
            if resp.status_code == 200:
                embeddings.append(resp.json()["embedding"])
            else:
                raise Exception(f"Ollama embed error: {resp.status_code}")
        return embeddings


ollama_ef = OllamaEmbeddings()


# ── ChromaDB helpers ──────────────────────────────────────────
def get_client():
    return chromadb.Client(
        chromadb.config.Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory="./chroma_db",
        )
    )


def get_or_create_collection(client):
    try:
        return client.get_collection(COLLECTION_NAME, embedding_function=ollama_ef)
    except:
        return client.create_collection(COLLECTION_NAME, embedding_function=ollama_ef)


# ── Text helpers ──────────────────────────────────────────────
def chunk_text(text):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start : start + CHUNK_SIZE])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ── Routes ────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_file():
    """Upload file(s), chunk, embed, store in ChromaDB"""
    if "files" not in request.files:
        return jsonify({"error": "No files provided"}), 400

    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "No files selected"}), 400

    client = get_client()
    collection = get_or_create_collection(client)
    total_chunks = 0
    uploaded_names = []

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            chunks = chunk_text(content)
            ids = [f"{filename}_{uuid.uuid4().hex[:8]}" for _ in chunks]
            metadatas = [{"source": filename} for _ in chunks]

            collection.add(documents=chunks, metadatas=metadatas, ids=ids)
            total_chunks += len(chunks)
            uploaded_names.append(filename)

    client.persist()

    return jsonify(
        {
            "message": f"Uploaded {len(uploaded_names)} file(s), created {total_chunks} chunks",
            "files": uploaded_names,
            "chunks": total_chunks,
        }
    )


@app.route("/chat", methods=["POST"])
def chat():
    """RAG chat: retrieve context → send to Ollama → return answer"""
    data = request.get_json()
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "Empty question"}), 400

    client = get_client()
    try:
        collection = client.get_collection(COLLECTION_NAME, embedding_function=ollama_ef)
    except:
        return jsonify({"error": "No documents uploaded yet. Upload files first."}), 400

    count = collection.count()
    if count == 0:
        return jsonify({"error": "No documents in database. Upload files first."}), 400

    # Retrieve relevant chunks
    n = min(TOP_K, count)
    results = collection.query(query_texts=[question], n_results=n)

    context_chunks = results["documents"][0]
    context = "\n\n".join(context_chunks)
    sources = list(set(m["source"] for m in results["metadatas"][0]))

    # Build prompt
    full_prompt = f"""Use the following context to answer the question. Be thorough and detailed. If you cannot answer based on the context, say so.

Context:
{context}

Question: {question}

Answer:"""

    # Query Ollama
    payload = {"model": OLLAMA_MODEL, "prompt": full_prompt, "stream": False}
    resp = requests.post(OLLAMA_URL, json=payload)

    if resp.status_code == 200:
        answer = resp.json()["response"]
    else:
        answer = f"Error communicating with Ollama: {resp.status_code}"

    return jsonify({"answer": answer, "sources": sources, "chunks_used": len(context_chunks)})


@app.route("/files", methods=["GET"])
def list_files():
    """List all uploaded files and chunk count"""
    client = get_client()
    try:
        collection = client.get_collection(COLLECTION_NAME, embedding_function=ollama_ef)
        count = collection.count()
    except:
        count = 0

    files = [
        f
        for f in os.listdir(UPLOAD_FOLDER)
        if f.endswith((".txt", ".md")) and f != ".gitkeep"
    ]
    return jsonify({"files": files, "total_chunks": count})


@app.route("/clear", methods=["POST"])
def clear_data():
    """Clear all documents from ChromaDB"""
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
        client.persist()
    except:
        pass
    return jsonify({"message": "All documents cleared"})


# ── Run ───────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 Starting RAG Web UI at http://localhost:5000")
    app.run(debug=True, port=5000)
