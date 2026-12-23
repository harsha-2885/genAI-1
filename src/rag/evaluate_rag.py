
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from rag_price_predictor import predict_price


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEST_FILE = PROJECT_ROOT / "data" / "processed" / "test.jsonl"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "rag_predictions.jsonl"

# Number of products to evaluate initially
NUM_SAMPLES = 20


# Load test products
test_products = []

with open(TEST_FILE, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            test_products.append(json.loads(line))


# Load existing predictions to avoid repeating API calls
completed_predictions = {}

if OUTPUT_FILE.exists():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)
                completed_predictions[record["id"]] = record


# Evaluate products
y_true = []
y_pred = []

for index, product in enumerate(test_products[:NUM_SAMPLES], start=1):

    product_id = product["id"]
    actual_price = float(product["price"])

    if product_id in completed_predictions:
        print(f"Using saved prediction for product {index}")

        predicted_price = float(
            completed_predictions[product_id]["predicted_price"]
        )

    else:
        print(f"\nPredicting product {index}/{NUM_SAMPLES}")

        description = (
            f"Title: {product['title']}\n"
            f"Category: {product['category']}\n"
            f"Description: {product['full']}"
        )

        result = predict_price(description)

        predicted_price = float(result["predicted_price"])

        record = {
            "id": product_id,
            "title": product["title"],
            "actual_price": actual_price,
            "predicted_price": predicted_price,
            "reasoning": result["reasoning"]
        }

        with open(OUTPUT_FILE, "a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")

    y_true.append(actual_price)
    y_pred.append(predicted_price)

    print(f"Actual price:    ${actual_price:.2f}")
    print(f"Predicted price: ${predicted_price:.2f}")


# Calculate evaluation metrics
mae = mean_absolute_error(y_true, y_pred)
rmse = np.sqrt(mean_squared_error(y_true, y_pred))
r2 = r2_score(y_true, y_pred)


# Display results
print("\n" + "=" * 45)
print("RAG PRICE PREDICTION EVALUATION")
print("=" * 45)

print(f"Products evaluated: {len(y_true)}")
print(f"MAE:  ${mae:.2f}")
print(f"RMSE: ${rmse:.2f}")
print(f"R2 Score: {r2:.4f}")

print("\nPredictions saved to:", OUTPUT_FILE)
