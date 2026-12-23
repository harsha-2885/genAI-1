
import json
from pathlib import Path

DATASET_PATH = Path("data/curated/appliances_curated.jsonl")

print("Verifying curated dataset...\n")

with open(DATASET_PATH, "r", encoding="utf-8") as file:

    for index, line in enumerate(file):

        if index == 5:
            break

        item = json.loads(line)

        print(f"\nProduct {index + 1}")
        print("Title:", item["title"])
        print("Category:", item["category"])
        print("Price:", item["price"])
        print("Description length:", len(item["full"]))
        print("Weight:", item["weight"])
        print("ID:", item["id"])

print("\nVerification completed.")
