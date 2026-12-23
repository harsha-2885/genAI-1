
import json
from pathlib import Path
import matplotlib.pyplot as plt

DATASET_PATH = Path("data/raw/appliances_metadata.jsonl")

prices = []

# Read product prices from the dataset
with open(DATASET_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if not line.strip():
            continue

        item = json.loads(line)
        price = item.get("price")

        if price is not None:
            try:
                prices.append(float(price))
            except (ValueError, TypeError):
                pass

print("Total valid prices:", len(prices))

# Plot price distribution
plt.figure(figsize=(12, 6))

plt.hist(prices, bins=50, edgecolor="black")

plt.title("Amazon Appliances - Price Distribution")
plt.xlabel("Product Price ($)")
plt.ylabel("Number of Products")

plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.show()
