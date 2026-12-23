import json
from pathlib import Path
from sklearn.model_selection import train_test_split

INPUT_PATH = Path("data/processed/train_preprocessed_sample.jsonl")
OUTPUT_PATH = Path("data/processed/llm_test_items.jsonl")

# Load preprocessed products
items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

# Keep only products with summaries and prices
items = [
    item for item in items
    if item.get("summary", "").strip()
    and item.get("price") is not None
]

# Use the same split as our neural network
train_items, test_items = train_test_split(
    items,
    test_size=0.2,
    random_state=42
)

# Save the 20 test products
with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    for item in test_items:
        file.write(json.dumps(item, ensure_ascii=False) + "\n")

print("Total products:", len(items))
print("LLM test products:", len(test_items))
print("Saved to:", OUTPUT_PATH)

print("\nFirst test product:")
print(test_items[0]["summary"])
print("\nActual price:", test_items[0]["price"])