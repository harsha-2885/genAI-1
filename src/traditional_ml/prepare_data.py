import json
from pathlib import Path

INPUT_PATH = Path("data/processed/train_preprocessed_sample.jsonl")

items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

print("Total products loaded:", len(items))

descriptions = []
prices = []

for item in items:
    summary = item.get("summary", "").strip()
    price = item.get("price")

    if summary and price is not None:
        descriptions.append(summary)
        prices.append(float(price))

print("Total descriptions:", len(descriptions))
print("Total prices:", len(prices))

print("\nSample description:")
print(descriptions[0])

print("\nSample price:")
print(prices[0])

from sklearn.feature_extraction.text import CountVectorizer

# Create CountVectorizer
vectorizer = CountVectorizer()

# Convert descriptions into numerical features
X = vectorizer.fit_transform(descriptions)

# Convert prices into numerical target values
y = prices

print("\nBag of Words Results")
print("Feature matrix shape:", X.shape)
print("Target values:", len(y))

print("\nFirst 10 words in vocabulary:")
print(vectorizer.get_feature_names_out()[:10])

print("\nFirst product numerical representation:")
print(X.toarray()[0])