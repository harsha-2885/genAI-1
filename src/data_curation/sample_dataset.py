
import json
import numpy as np
from pathlib import Path

# Input and output files
INPUT_PATH = Path("data/curated/appliances_curated.jsonl")
OUTPUT_PATH = Path("data/curated/appliances_sampled.jsonl")

# Load all curated products
items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

print("Original products:", len(items))

# Extract product prices
prices = np.array([item["price"] for item in items])

# Calculate weights by squaring prices
weights = prices ** 2

# Convert weights into probabilities
probabilities = weights / weights.sum()

# Select 20,000 products using weighted sampling
np.random.seed(42)

selected_indices = np.random.choice(
    len(items),
    size=20000,
    replace=False,
    p=probabilities
)

# Select products using the chosen indices
sampled_items = [items[i] for i in selected_indices]

# Shuffle the sampled products
np.random.shuffle(sampled_items)

# Save sampled dataset
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    for item in sampled_items:
        file.write(json.dumps(item) + "\n")

print("\n========== SAMPLING RESULTS ==========")
print("Original products:", len(items))
print("Sampled products:", len(sampled_items))
print("Saved to:", OUTPUT_PATH)
