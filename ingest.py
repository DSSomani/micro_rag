#!/usr/bin/env python3
"""
Ingest .txt and .md files from data/ folder into ChromaDB
"""
import os
import glob
import chromadb
from chromadb.utils import embedding_functions
import requests

# Configuration
DATA_FOLDER = "data"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
COLLECTION_NAME = "documents"
OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"


class OllamaEmbeddings(embedding_functions.EmbeddingFunction):
    """Custom Ollama embedding function for ChromaDB 0.3.x"""
    
    def __call__(self, texts):
        embeddings = []
        for text in texts:
            response = requests.post(
                OLLAMA_URL,
                json={"model": EMBED_MODEL, "prompt": text}
            )
            if response.status_code == 200:
                embeddings.append(response.json()['embedding'])
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        return embeddings

def read_files():
    """Read all .txt and .md files from data folder"""
    files = glob.glob(f"{DATA_FOLDER}/*.txt") + glob.glob(f"{DATA_FOLDER}/*.md")
    
    documents = []
    for file_path in files:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            documents.append({
                'content': content,
                'source': os.path.basename(file_path)
            })
    
    print(f"✓ Loaded {len(documents)} files")
    return documents

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    
    return chunks

def ingest():
    """Main ingestion pipeline"""
    print("🚀 Starting ingestion...")
    
    # Read files
    documents = read_files()
    
    if not documents:
        print("❌ No files found in data/ folder. Add some .txt or .md files first.")
        return
    
    # Chunk documents
    all_chunks = []
    all_metadata = []
    
    for doc in documents:
        chunks = chunk_text(doc['content'])
        all_chunks.extend(chunks)
        all_metadata.extend([{'source': doc['source']} for _ in chunks])
    
    print(f"✓ Created {len(all_chunks)} chunks")
    
    # Initialize ChromaDB with Ollama embeddings
    client = chromadb.Client(chromadb.config.Settings(
        chroma_db_impl="duckdb+parquet",
        persist_directory="./chroma_db"
    ))
    
    # Use custom Ollama embedding function
    ollama_ef = OllamaEmbeddings()
    
    # Delete existing collection if it exists
    try:
        client.delete_collection(name=COLLECTION_NAME)
        print("✓ Cleared existing collection")
    except:
        pass
    
    # Create collection
    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=ollama_ef
    )
    
    # Add documents to ChromaDB
    ids = [f"doc_{i}" for i in range(len(all_chunks))]
    
    print("⏳ Creating embeddings and storing in ChromaDB...")
    collection.add(
        documents=all_chunks,
        metadatas=all_metadata,
        ids=ids
    )
    
    print(f"✅ Successfully ingested {len(all_chunks)} chunks into ChromaDB")
    print(f"📁 Database stored at: ./chroma_db")
    
    # Persist the data
    client.persist()

if __name__ == "__main__":
    ingest()
