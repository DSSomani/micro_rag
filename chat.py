#!/usr/bin/env python3
"""
Chat interface for querying the RAG system
"""
import chromadb
from chromadb.utils import embedding_functions
import requests
import json

# Configuration
COLLECTION_NAME = "documents"
TOP_K = 9  # Retrieve up to 9 most relevant chunks
OLLAMA_MODEL = "llama3.2"#"glm-5:cloud"
OLLAMA_URL = "http://localhost:11434/api/generate"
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

def query_ollama(prompt, context):
    """Send question with context to Ollama"""
    
    # Build the full prompt with context
    full_prompt = f"""Use the following context to answer the question. If you cannot answer based on the context, say so.

Context:
{context}

Question: {prompt}

Answer:"""
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False
    }
    
    response = requests.post(OLLAMA_URL, json=payload)
    
    if response.status_code == 200:
        return response.json()['response']
    else:
        return f"Error: {response.status_code}"

def chat():
    """Main chat loop"""
    print("🤖 Minimal RAG Chat")
    print("=" * 50)
    
    # Initialize ChromaDB
    try:
        client = chromadb.Client(chromadb.config.Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory="./chroma_db"
        ))
        
        ollama_ef = OllamaEmbeddings()
        
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=ollama_ef
        )
        
        print(f"✓ Connected to ChromaDB ({collection.count()} chunks loaded)")
        
    except Exception as e:
        print(f"❌ Error connecting to ChromaDB: {e}")
        print("💡 Run 'python ingest.py' first to create the database")
        return
    
    print("\nType your questions (or 'quit' to exit)\n")
    
    while True:
        question = input("You: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not question:
            continue
        
        # Retrieve relevant chunks
        print("🔍 Searching...")
        results = collection.query(
            query_texts=[question],
            n_results=TOP_K
        )
        
        # Combine retrieved chunks into context
        context_chunks = results['documents'][0]
        context = "\n\n".join(context_chunks)
        
        # Show sources
        sources = [meta['source'] for meta in results['metadatas'][0]]
        print(f"📚 Sources: {', '.join(set(sources))}")
        
        # Get answer from Ollama
        print("💭 Thinking...\n")
        answer = query_ollama(question, context)
        
        print(f"Assistant: {answer}\n")
        print("-" * 50 + "\n")

if __name__ == "__main__":
    chat()
