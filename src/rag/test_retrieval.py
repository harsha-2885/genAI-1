
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "rag_vector_db"

COLLECTION_NAME = "appliance_products"

print("Loading embedding model...")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=str(DB_PATH))
collection = client.get_collection(COLLECTION_NAME)

query = "Replacement refrigerator water filter"

query_embedding = embedding_model.encode(query).tolist()

results = collection.query(
    query_embeddings=[query_embedding],
    n_results=5
)

print("\nTop 5 similar products:\n")

for i in range(len(results["ids"][0])):
    print(f"Product {i + 1}")
    print("Title:", results["metadatas"][0][i]["title"])
    print("Price:", results["metadatas"][0][i]["price"])
    print("Similarity distance:", results["distances"][0][i])
    print("-" * 50)
