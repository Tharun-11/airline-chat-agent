import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]


def build_knowledge(
        csv_path: str, 
        collection_name: str = "faq_collection", 
        embedding_model: str = "all-MiniLM-L6-v2", 
        persist_directory: Optional[str] = None
) -> chromadb.Collection:
    '''
    Ingest CSV into a persistent ChromaDB collection with embeddings.

    Args:
        csv_path (str): Path to the CSV file
        collection_name (str): Name of ChromaDB Collection
        embedding_model (str): Sentence transformer model for embeddings
        persist_directory (str, optional): Directory to persist ChromaDB data

    Returns:
        chromadb.Collection: Populated ChromaDB collection
    '''
    #Initialize embeddings
    model = SentenceTransformer(embedding_model)

    #Configure chromaDB client with optional persistence
    chroma_client = chromadb.PersistentClient(path=persist_directory) if persist_directory else chromadb.Client()

    #create or get collection
    try:
        collection = chroma_client.get_collection(name=collection_name)
    except:
        collection = chroma_client.create_collection(name=collection_name)

    #load CSV file
    df = pd.read_csv(csv_path)

    #generate embeddings
    embeddings = model.encode(df["question"].tolist()).tolist()

    #Add to collection
    collection.add(
        embeddings = embeddings,
        documents = df["question"].tolist(),
        metadatas = [{"answer": answer} for answer in df["answer"]],
        ids = df["id"].tolist()
    )
    return collection

#Example Usage
if __name__ == "__main__":
    collection = build_knowledge(
        csv_path=str(BACKEND_DIR / "resources" / "airline_faqs.csv"),
        persist_directory=str(BACKEND_DIR / "chroma_storage"),
        collection_name="airline_faqs"
    )
    print(f"Ingested {collection.count()} documents into {collection.name}")
