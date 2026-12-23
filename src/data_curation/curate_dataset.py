
import json
from pathlib import Path

from parser import parse


# Input and output paths
RAW_DATASET = Path("data/raw/appliances_metadata.jsonl")
CURATED_DATASET = Path("data/curated/appliances_curated.jsonl")

# Store successfully curated products
curated_items = []

total_records = 0
rejected_records = 0


# Read the raw dataset
with open(RAW_DATASET, "r", encoding="utf-8") as file:

    for line in file:

        if not line.strip():
            continue

        raw_item = json.loads(line)
        total_records += 1

        # Convert raw record into a structured Item
        item = parse(raw_item)

        if item is not None:
            curated_items.append(item)
        else:
            rejected_records += 1


# Create output directory if necessary
CURATED_DATASET.parent.mkdir(parents=True, exist_ok=True)


# Save curated products as JSONL
with open(CURATED_DATASET, "w", encoding="utf-8") as file:

    for item in curated_items:
        file.write(item.model_dump_json() + "\n")


# Display results
print("\n========== CURATION RESULTS ==========")

print("Total raw records:", total_records)
print("Accepted products:", len(curated_items))
print("Rejected products:", rejected_records)

print("\nCurated dataset saved to:", CURATED_DATASET)
