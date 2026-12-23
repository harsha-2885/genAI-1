
import json
from pathlib import Path
import matplotlib.pyplot as plt

DATASET_PATH = Path("data/curated/appliances_curated.jsonl")

prices = []

with open(DATASET_PATH, "r", encoding="utf-8") as file:
    for line in file:
        item = json.loads(line)
        prices.append(item["price"])

print("Total products:", len(prices))
print("Minimum price:", min(prices))
print("Maximum price:", max(prices))
print("Average price:", sum(prices) / len(prices))

# Divide products into price ranges
ranges = [
    (0, 50),
    (50, 100),
    (100, 200),
    (200, 500),
    (500, 1000)
]

print("\nPRICE RANGE DISTRIBUTION")

for lower, upper in ranges:
    count = sum(1 for price in prices if lower <= price < upper)
    print(f"${lower} - ${upper}: {count} products")

# Plot histogram
plt.figure(figsize=(10, 5))
plt.hist(prices, bins=50, edgecolor="black")

plt.title("Curated Product Price Distribution")
plt.xlabel("Product Price ($)")
plt.ylabel("Number of Products")

plt.tight_layout()
plt.show()
