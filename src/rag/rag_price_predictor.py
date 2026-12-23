
import os
import json
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from langchain_google_genai import ChatGoogleGenerativeAI


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "rag_vector_db"

COLLECTION_NAME = "appliance_products"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 5


# --------------------------------------------------
# 2. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

load_dotenv(PROJECT_ROOT / ".env")


# --------------------------------------------------
# 3. INITIALIZE EMBEDDING MODEL
# --------------------------------------------------

print("Loading embedding model...")

embedding_model = SentenceTransformer(EMBEDDING_MODEL)


# --------------------------------------------------
# 4. CONNECT TO CHROMADB
# --------------------------------------------------

print("Connecting to vector database...")

chroma_client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = chroma_client.get_collection(
    name=COLLECTION_NAME
)

print("RAG components initialized!")
print("Products available:", collection.count())


# --------------------------------------------------
# 5. INITIALIZE GEMINI
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)

print("Gemini LLM initialized!")


# --------------------------------------------------
# 6. RETRIEVE SIMILAR PRODUCTS
# --------------------------------------------------

def retrieve_similar_products(query):
    """
    Retrieve the top 5 products similar to the given query.
    """

    # Convert query into an embedding vector
    query_embedding = embedding_model.encode(query).tolist()

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=TOP_K
    )

    # Prepare retrieved product information
    retrieved_products = []

    for i in range(len(results["ids"][0])):
        product = {
            "title": results["metadatas"][0][i]["title"],
            "price": results["metadatas"][0][i]["price"],
            "distance": results["distances"][0][i]
        }

        retrieved_products.append(product)

    return retrieved_products


# --------------------------------------------------
# 7. BUILD PRODUCT CONTEXT
# --------------------------------------------------

def build_product_context(products):
    """
    Convert retrieved products into readable context for Gemini.
    """

    context = ""

    for i, product in enumerate(products, start=1):
        context += (
            f"Product {i}:\n"
            f"Title: {product['title']}\n"
            f"Price: ${product['price']:.2f}\n"
            f"Similarity distance: {product['distance']:.4f}\n\n"
        )

    return context


# --------------------------------------------------
# 8. BUILD PRICE PREDICTION PROMPT
# --------------------------------------------------

def build_price_prompt(product_description, product_context):

    prompt = f"""
You are an expert product price prediction assistant.

Your task is to estimate the price of a product based on similar
products and their actual prices.

NEW PRODUCT:
{product_description}

SIMILAR PRODUCTS FROM THE DATABASE:
{product_context}

INSTRUCTIONS:
1. Compare the new product with the retrieved products.
2. Consider product type, brand, features, and specifications.
3. Use the retrieved prices as reference points.
4. Estimate a realistic market price.
5. Do not simply calculate the average of all retrieved prices.
6. Return a positive numeric price.
7. Return valid JSON only, without Markdown code fences.

Required JSON format:

{{
    "predicted_price": 45.99,
    "reasoning": "Brief explanation of the estimated price."
}}
"""

    return prompt


# --------------------------------------------------
# 9. PREDICT PRODUCT PRICE USING RAG
# --------------------------------------------------

def predict_price(product_description):
    """
    Predict product price using retrieval-augmented generation.
    """

    # Step 1: Retrieve similar products
    similar_products = retrieve_similar_products(
        product_description
    )

    # Step 2: Format retrieved products
    product_context = build_product_context(
        similar_products
    )

    # Step 3: Build the prompt
    prompt = build_price_prompt(
        product_description,
        product_context
    )

    # Step 4: Send prompt to Gemini
    response = llm.invoke(prompt)

    # Step 5: Extract text from Gemini response
    if isinstance(response.content, list):

        text_parts = []

        for item in response.content:

            if isinstance(item, str):
                text_parts.append(item)

            elif isinstance(item, dict) and "text" in item:
                text_parts.append(item["text"])

        response_text = "\n".join(text_parts)

    else:
        response_text = str(response.content)

    # Step 6: Remove optional Markdown code fences
    response_text = response_text.strip()

    response_text = re.sub(
        r"^```(?:json)?\s*",
        "",
        response_text
    )

    response_text = re.sub(
        r"\s*```$",
        "",
        response_text
    )

    # Step 7: Convert JSON text into Python dictionary
    prediction = json.loads(response_text)

    # Step 8: Validate predicted price
    predicted_price = float(prediction["predicted_price"])

    if predicted_price <= 0:
        raise ValueError("Gemini returned an invalid price.")

    prediction["predicted_price"] = predicted_price

    return prediction


# --------------------------------------------------
# 10. TEST THE RAG PRICE PREDICTOR
# --------------------------------------------------

if __name__ == "__main__":

    product_description = """
    Samsung double door refrigerator with frost-free
    technology, 253 litres capacity and digital inverter.
    """

    result = predict_price(product_description)

    print("\nRAG PRICE PREDICTION")
    print("--------------------")

    print(
        "Predicted Price:",
        f"${result['predicted_price']:.2f}"
    )

    print("Reasoning:", result["reasoning"])
