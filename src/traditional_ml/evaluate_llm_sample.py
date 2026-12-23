import json
import os
import re
from pathlib import Path

from groq import Groq
from dotenv import load_dotenv
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

INPUT_PATH = Path("data/processed/llm_test_items.jsonl")

# Load only the first 5 test products
with open(INPUT_PATH, "r", encoding="utf-8") as file:
    items = [json.loads(line) for line in file][:5]

actual_prices = []
predicted_prices = []

for index, item in enumerate(items, start=1):
    prompt = f"""
Estimate the price of this product.

Product description:
{item['summary']}

Respond with the price. No explanation.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    response_text = response.choices[0].message.content

    match = re.search(r"\d+(?:\.\d+)?", response_text.replace(",", ""))

    if not match:
        print(f"Could not extract prediction for product {index}: {response_text}")
        continue

    prediction = float(match.group())

    actual_prices.append(float(item["price"]))
    predicted_prices.append(prediction)

    print(f"\nProduct {index}")
    print("Actual price:", item["price"])
    print("Predicted price:", prediction)

if len(actual_prices) >= 2:
    mae = mean_absolute_error(actual_prices, predicted_prices)
    rmse = np.sqrt(mean_squared_error(actual_prices, predicted_prices))
    r2 = r2_score(actual_prices, predicted_prices)

    print("\n===== LLM Evaluation Results =====")
    print(f"Products evaluated: {len(actual_prices)}")
    print(f"MAE: ${mae:.2f}")
    print(f"RMSE: ${rmse:.2f}")
    print(f"R2 Score: {r2:.4f}")
else:
    print("\nNot enough valid predictions to calculate evaluation metrics.")