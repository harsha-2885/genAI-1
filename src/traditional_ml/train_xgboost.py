import joblib

import json
from pathlib import Path

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split

# Load dataset
INPUT_PATH = Path("data/processed/train_preprocessed_sample.jsonl")

items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

# Extract descriptions and prices
descriptions = [item["summary"] for item in items]
prices = [float(item["price"]) for item in items]

# Convert text into numerical features
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(descriptions)
y = prices

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("Products loaded:", len(items))
print("Feature matrix:", X.shape)
print("Training samples:", X_train.shape[0])
print("Testing samples:", X_test.shape[0])


from xgboost import XGBRegressor

# Create XGBoost model
model = XGBRegressor(
    n_estimators=100,
    learning_rate=0.1,
    max_depth=3,
    random_state=42,
    objective="reg:squarederror"
)

# Train model
model.fit(X_train, y_train)

print("\nXGBoost training completed!")


import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# Predict prices
predictions = model.predict(X_test)

# Calculate metrics
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("\nXGBoost Model Evaluation")
print("-------------------------")
print("Mean Absolute Error:", round(mae, 2))
print("Root Mean Squared Error:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

print("\nActual vs Predicted Prices")

for actual, predicted in zip(y_test[:10], predictions[:10]):
    print(f"Actual: ${actual:.2f} | Predicted: ${predicted:.2f}")



# Save model and vectorizer
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(model, MODEL_DIR / "xgboost_model.pkl")
joblib.dump(vectorizer, MODEL_DIR / "xgboost_vectorizer.pkl")

print("\nXGBoost model and vectorizer saved successfully!")