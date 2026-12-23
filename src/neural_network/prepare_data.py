import json
import numpy as np
import torch

from pathlib import Path
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.model_selection import train_test_split
# Load preprocessed product data
INPUT_PATH = Path("data/processed/train_preprocessed_sample.jsonl")

items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

# Extract product descriptions and prices
descriptions = []
prices = []

for item in items:
    summary = item.get("summary", "").strip()
    price = item.get("price")

    if summary and price is not None:
        descriptions.append(summary)
        prices.append(float(price))

print("Total products:", len(items))
print("Valid descriptions:", len(descriptions))
print("Valid prices:", len(prices))

print("\nFirst product description:")
print(descriptions[0])

print("\nFirst product price:")
print(prices[0])




# Convert prices into a NumPy array
y = np.array(prices, dtype=np.float32)

# Convert descriptions into numerical features
vectorizer = HashingVectorizer(
    n_features=5000,
    binary=True,
    norm=None,
    alternate_sign=False
)

X = vectorizer.transform(descriptions)

print("\nHashingVectorizer Results")
print("-------------------------")
print("Feature matrix shape:", X.shape)
print("Target array shape:", y.shape)
print("Total non-zero features:", X.nnz)


# Split the dataset into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Convert sparse matrices into dense NumPy arrays
X_train = X_train.toarray().astype(np.float32)
X_test = X_test.toarray().astype(np.float32)

# Convert NumPy arrays into PyTorch tensors
X_train_tensor = torch.tensor(X_train)
X_test_tensor = torch.tensor(X_test)

y_train_tensor = torch.tensor(y_train, dtype=torch.float32).view(-1, 1)
y_test_tensor = torch.tensor(y_test, dtype=torch.float32).view(-1, 1)

print("\nDataset Split Results")
print("---------------------")
print("Training input:", X_train_tensor.shape)
print("Testing input:", X_test_tensor.shape)
print("Training prices:", y_train_tensor.shape)
print("Testing prices:", y_test_tensor.shape)

