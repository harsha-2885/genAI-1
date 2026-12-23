
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "train.jsonl"
DB_PATH = PROJECT_ROOT / "data" / "rag_vector_db"

COLLECTION_NAME = "appliance_products"

# Load the embedding model
print("Loading embedding model...")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to persistent ChromaDB
client = chromadb.PersistentClient(path=str(DB_PATH))

# Create a fresh collection
try:
    client.delete_collection(COLLECTION_NAME)
except Exception:
    pass

collection = client.create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

print("Reading training products...")

documents = []
metadatas = []
ids = []

with open(DATA_PATH, "r", encoding="utf-8") as file:
    for line in file:
        product = json.loads(line)

        title = product.get("title", "")
        category = product.get("category", "")
        description = product.get("full", "")
        price = product.get("price")

        if not title or not description or price is None:
            continue

        text = (
            f"Product: {title}\n"
            f"Category: {category}\n"
            f"Description: {description}"
        )

        documents.append(text)
        metadatas.append({
            "price": float(price),
            "title": title,
            "product_id": str(product.get("id", ""))
        })
        ids.append(str(product.get("id", "")))

print(f"Products prepared: {len(documents)}")

# Embed and store in batches
BATCH_SIZE = 256

for start in range(0, len(documents), BATCH_SIZE):
    end = start + BATCH_SIZE

    batch_documents = documents[start:end]
    batch_embeddings = embedding_model.encode(
        batch_documents,
        show_progress_bar=False
    ).tolist()

    collection.add(
        ids=ids[start:end],
        documents=batch_documents,
        metadatas=metadatas[start:end],
        embeddings=batch_embeddings
    )

    print(f"Stored {min(end, len(documents))}/{len(documents)} products")

print("\nVector database created successfully!")
print("Total stored products:", collection.count())
print("Database location:", DB_PATH)
