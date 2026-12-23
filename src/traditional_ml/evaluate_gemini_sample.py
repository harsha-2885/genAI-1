import json
import os
import re
import numpy as np

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

INPUT_PATH = Path("data/processed/llm_test_items.jsonl")
OUTPUT_PATH = Path("data/processed/gemini_predictions.jsonl")

MODEL = "gemini-3.5-flash-lite"

# Previously completed predictions from your 5-product evaluation.
INITIAL_RESULTS = [
    {"test_index": 1, "actual": 52.52, "predicted": 24.99},
    {"test_index": 2, "actual": 24.99, "predicted": 15.99},
    {"test_index": 3, "actual": 42.50, "predicted": 24.99},
    {"test_index": 4, "actual": 19.79, "predicted": 19.99},
    {"test_index": 5, "actual": 50.99, "predicted": 19.99},
]

# Load test products
with open(INPUT_PATH, "r", encoding="utf-8") as file:
    items = [json.loads(line) for line in file]

# Create output file and preserve previous results
if not OUTPUT_PATH.exists():
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        for result in INITIAL_RESULTS:
            file.write(json.dumps(result) + "\n")

# Load already completed predictions
results = {}

with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        result = json.loads(line)
        results[result["test_index"]] = result

print("Already completed:", len(results))
print("Total test products:", len(items))

# Evaluate remaining products
for index, item in enumerate(items, start=1):

    if index in results:
        print(f"Skipping product {index}: already evaluated")
        continue

    prompt = f"""
Estimate the price of this product.

Product description:
{item['summary']}

Respond with the price only.
No explanation.
"""

    print(f"\nEvaluating product {index}...")

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config={"temperature": 0}
        )

        response_text = response.text or ""

        match = re.search(
            r"\d[\d,]*(?:\.\d+)?",
            response_text.replace(",", "")
        )

        if not match:
            print("Could not extract price:", response_text)
            continue

        prediction = float(match.group())
        actual = float(item["price"])

        result = {
            "test_index": index,
            "actual": actual,
            "predicted": prediction
        }

        # Save immediately after every successful prediction
        with open(OUTPUT_PATH, "a", encoding="utf-8") as file:
            file.write(json.dumps(result) + "\n")

        results[index] = result

        print("Actual:", actual)
        print("Predicted:", prediction)

    except Exception as error:
        print("\nAPI request failed:", error)
        print("Your completed predictions have been saved.")
        print("Run this script again later to resume.")
        break

# Calculate metrics using all available results
ordered_results = [
    results[index] for index in sorted(results)
]

if len(ordered_results) >= 2:

    actual_prices = [
        result["actual"] for result in ordered_results
    ]

    predicted_prices = [
        result["predicted"] for result in ordered_results
    ]

    mae = mean_absolute_error(
        actual_prices, predicted_prices
    )

    rmse = np.sqrt(
        mean_squared_error(actual_prices, predicted_prices)
    )

    r2 = r2_score(actual_prices, predicted_prices)

    print("\n===== GEMINI EVALUATION RESULTS =====")
    print("Products evaluated:", len(ordered_results))
    print(f"MAE: ${mae:.2f}")
    print(f"RMSE: ${rmse:.2f}")
    print(f"R2 Score: {r2:.4f}")

print("\nPredictions saved to:", OUTPUT_PATH)