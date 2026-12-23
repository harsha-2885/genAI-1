
import json
import numpy as np
from pathlib import Path

INPUT_PATH = Path("data/curated/appliances_sampled.jsonl")
OUTPUT_DIR = Path("data/processed")

items = []

# Load sampled dataset
with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

# Shuffle reproducibly
np.random.seed(42)
np.random.shuffle(items)

# Split dataset
train = items[:18000]
validation = items[18000:19000]
test = items[19000:20000]

# Create output folder
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def save_dataset(data, filename):
    path = OUTPUT_DIR / filename

    with open(path, "w", encoding="utf-8") as file:
        for item in data:
            file.write(json.dumps(item) + "\n")

save_dataset(train, "train.jsonl")
save_dataset(validation, "validation.jsonl")
save_dataset(test, "test.jsonl")

print("Dataset splitting completed!")
print("Training products:", len(train))
print("Validation products:", len(validation))
print("Testing products:", len(test))
