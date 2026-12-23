
import json
from pathlib import Path

# Path to the raw dataset
DATASET_PATH = Path("data/raw/appliances_metadata.jsonl")

print("Inspecting Amazon Appliances dataset...\n")

total_records = 0
missing_prices = 0
prices = []

# Read the dataset one record at a time
with open(DATASET_PATH, "r", encoding="utf-8") as file:

    for line in file:
        if not line.strip():
            continue

        item = json.loads(line)
        total_records += 1

        # Check for missing prices
        price = item.get("price")

        if price is None:
            missing_prices += 1
        else:
            try:
                prices.append(float(price))
            except (ValueError, TypeError):
                pass

        # Display the first 3 records
        if total_records <= 3:
            print(f"\nRecord {total_records}:")
            print(json.dumps(item, indent=2, ensure_ascii=False))


# Dataset summary
print("\n========== DATASET SUMMARY ==========")
print("Total records:", total_records)
print("Records with missing prices:", missing_prices)
print("Records with prices:", total_records - missing_prices)


# Price analysis
print("\n========== PRICE ANALYSIS ==========")

print("Number of valid numeric prices:", len(prices))

if prices:
    print("Minimum price:", min(prices))
    print("Maximum price:", max(prices))
    print("Average price:", sum(prices) / len(prices))

    print("\n10 highest prices:")
    for price in sorted(prices, reverse=True)[:10]:
        print(price)
else:
    print("No valid numeric prices found.")
