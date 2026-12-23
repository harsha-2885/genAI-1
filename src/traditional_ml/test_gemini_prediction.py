import json
import os

from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

# Load the first test product
INPUT_PATH = Path("data/processed/llm_test_items.jsonl")

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    item = json.loads(file.readline())

prompt = f"""
Estimate the price of this product.

Product description:
{item['summary']}

Respond with the price only.
No explanation.
"""

# Ask Gemini to predict the price
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={
        "temperature": 0
    }
)

prediction = response.text

print("Product description:")
print(item["summary"])

print("\nActual price:", item["price"])
print("Gemini predicted price:", prediction)