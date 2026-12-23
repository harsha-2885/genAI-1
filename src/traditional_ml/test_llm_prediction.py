import json
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

INPUT_PATH = Path("data/processed/llm_test_items.jsonl")

# Load the first test product
with open(INPUT_PATH, "r", encoding="utf-8") as file:
    item = json.loads(file.readline())

# Create the prompt
prompt = f"""
Estimate the price of this product.

Product description:
{item['summary']}

Respond with the price.
No explanation.
"""

# Send the request to the LLM
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "user", "content": prompt}
    ],
    temperature=0
)

prediction = response.choices[0].message.content

print("Product description:")
print(item["summary"])

print("\nActual price:", item["price"])
print("LLM predicted price:", prediction)