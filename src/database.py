import os
import json
import chromadb
from chromadb.utils import embedding_functions

# Get base directory of the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "chroma_db")
SECTIONS_JSON_PATH = os.path.join(BASE_DIR, "data", "bns_sections.json")

# Initialize ChromaDB client
client = chromadb.PersistentClient(path=DB_PATH)

# Using default lightweight local embedding function (MiniLM-L6 ONNX)
default_ef = embedding_functions.DefaultEmbeddingFunction()

def get_collection():
    return client.get_or_create_collection(
        name="bns_laws",
        embedding_function=default_ef
    )

def initialize_database():
    """Reads sections from JSON and inserts/updates them in ChromaDB."""
    if not os.path.exists(SECTIONS_JSON_PATH):
        raise FileNotFoundError(f"Parsed BNS JSON not found at {SECTIONS_JSON_PATH}. Run parse_bns.py first.")
        
    with open(SECTIONS_JSON_PATH, "r", encoding="utf-8") as f:
        sections = json.load(f)
        
    collection = get_collection()
    
    # We will insert in chunks to avoid memory issues
    documents = []
    metadatas = []
    ids = []
    
    for sec in sections:
        sec_num = sec["section"]
        content = sec["content"]
        title = sec["title"]
        
        # Doc body contains both title and content to improve semantic retrieval quality
        doc_text = f"{title}\n{content}"
        
        documents.append(doc_text)
        metadatas.append({
            "section": sec_num,
            "title": title
        })
        ids.append(f"sec_{sec_num}")
        
    # Batch upsert into Chroma
    print(f"Upserting {len(documents)} sections into ChromaDB...")
    
    # Chroma handles batching, but let's batch manually to be safe (chunks of 100)
    batch_size = 100
    for i in range(0, len(documents), batch_size):
        end_idx = min(i + batch_size, len(documents))
        collection.upsert(
            documents=documents[i:end_idx],
            metadatas=metadatas[i:end_idx],
            ids=ids[i:end_idx]
        )
        
    print("Database initialization complete.")

def search_laws(query: str, limit: int = 4):
    """
    Search BNS sections matching the query.
    Returns a list of dicts: [{'section': int, 'title': str, 'content': str, 'distance': float}]
    """
    collection = get_collection()
    results = collection.query(
        query_texts=[query],
        n_results=limit
    )
    
    hits = []
    if not results or not results['ids'] or len(results['ids'][0]) == 0:
        return hits
        
    for i in range(len(results['ids'][0])):
        doc_id = results['ids'][0][i]
        doc_text = results['documents'][0][i]
        metadata = results['metadatas'][0][i]
        distance = results['distances'][0][i] if 'distances' in results else 0.0
        
        # Split title and content from document text
        content = doc_text.split('\n', 1)[1] if '\n' in doc_text else doc_text
        
        hits.append({
            "section": metadata["section"],
            "title": metadata["title"],
            "content": content,
            "distance": distance
        })
        
    return hits

if __name__ == "__main__":
    # Test script initialization and search
    initialize_database()
    print("\nTesting Search for 'theft of vehicle'...")
    results = search_laws("theft of vehicle", limit=2)
    for r in results:
        print(f"\n[Matched Section {r['section']}] - Distance: {r['distance']:.4f}")
        print(r['content'][:200] + "...")
