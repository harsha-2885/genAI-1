
import json
import matplotlib.pyplot as plt
from pathlib import Path

def load_prices(file_path):
    prices = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                item = json.loads(line)
                prices.append(item["price"])

    return prices


# Load both datasets
original_prices = load_prices(
    Path("data/curated/appliances_curated.jsonl")
)

sampled_prices = load_prices(
    Path("data/curated/appliances_sampled.jsonl")
)

# Display statistics
print("ORIGINAL DATASET")
print("Products:", len(original_prices))
print("Average price:", sum(original_prices) / len(original_prices))

print("\nSAMPLED DATASET")
print("Products:", len(sampled_prices))
print("Average price:", sum(sampled_prices) / len(sampled_prices))

# Use identical price ranges for comparison
bins = range(0, 1050, 50)

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.hist(original_prices, bins=bins, edgecolor="black")
plt.title("Original Price Distribution")
plt.xlabel("Price ($)")
plt.ylabel("Number of Products")

plt.subplot(1, 2, 2)
plt.hist(sampled_prices, bins=bins, edgecolor="black")
plt.title("Weighted Sample Price Distribution")
plt.xlabel("Price ($)")
plt.ylabel("Number of Products")

plt.tight_layout()
plt.show()


# Compare percentage distribution

ranges = [
    (0, 50),
    (50, 100),
    (100, 200),
    (200, 500),
    (500, 1000)
]

print("\nPRICE DISTRIBUTION COMPARISON")

for lower, upper in ranges:

    original_count = sum(
        1 for price in original_prices
        if lower <= price < upper
    )

    sampled_count = sum(
        1 for price in sampled_prices
        if lower <= price < upper
    )

    original_percentage = (
        original_count / len(original_prices)
    ) * 100

    sampled_percentage = (
        sampled_count / len(sampled_prices)
    ) * 100

    print(f"\nPrice range: ${lower} - ${upper}")
    print(f"Original: {original_percentage:.2f}%")
    print(f"Sampled:  {sampled_percentage:.2f}%")

