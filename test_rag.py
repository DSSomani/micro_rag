#!/usr/bin/env python3
"""
Quick test script to verify the RAG system works
"""
import chromadb
from chromadb.utils import embedding_functions
import requests

COLLECTION_NAME = "documents"
OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"


class OllamaEmbeddings(embedding_functions.EmbeddingFunction):
    """Custom Ollama embedding function for ChromaDB 0.3.x"""
    
    def __call__(self, texts):
        embeddings = []
        for text in texts:
            response = requests.post(
                OLLAMA_EMBED_URL,
                json={"model": EMBED_MODEL, "prompt": text}
            )
            if response.status_code == 200:
                embeddings.append(response.json()['embedding'])
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        return embeddings


def test_query():
    """Test a simple query"""
    print("🧪 Testing RAG System")
    print("=" * 50)
    
    # Connect to ChromaDB
    client = chromadb.Client(chromadb.config.Settings(
        chroma_db_impl="duckdb+parquet",
        persist_directory="./chroma_db"
    ))
    
    ollama_ef = OllamaEmbeddings()
    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=ollama_ef
    )
    
    print(f"✓ Connected ({collection.count()} chunks loaded)\n")
    
    # Test query
    question = "What is machine learning?"
    print(f"Question: {question}")
    
    results = collection.query(
        query_texts=[question],
        n_results=3
    )
    
    print(f"\n📚 Retrieved {len(results['documents'][0])} chunks:\n")
    for i, doc in enumerate(results['documents'][0], 1):
        print(f"Chunk {i}: {doc[:100]}...")
        print()
    
    print("✅ Retrieval works! Now test with Ollama:")
    print("   Run: ollama run glm-5:cloud")
    print("   Then: python chat.py")


if __name__ == "__main__":
    test_query()
