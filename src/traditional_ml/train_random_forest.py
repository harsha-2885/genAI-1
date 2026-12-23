import joblib
from pathlib import Path

import json
from pathlib import Path

from sklearn.feature_extraction.text import CountVectorizer

INPUT_PATH = Path("data/processed/train_preprocessed_sample.jsonl")

items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))

descriptions = [item["summary"] for item in items]
prices = [float(item["price"]) for item in items]

print("Products loaded:", len(items))


vectorizer = CountVectorizer()

X = vectorizer.fit_transform(descriptions)
y = prices

print("Feature matrix:", X.shape)
print("Target values:", len(y))


from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

print("Training samples:", X_train.shape[0])
print("Testing samples:", X_test.shape[0])


from sklearn.ensemble import RandomForestRegressor

model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

print("\nRandom Forest training completed!")


from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

# Predict prices for test products
predictions = model.predict(X_test)

# Calculate evaluation metrics
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("\nModel Evaluation")
print("-------------------------")
print("Mean Absolute Error:", round(mae, 2))
print("Root Mean Squared Error:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

print("\nActual vs Predicted Prices")

for actual, predicted in zip(y_test[:10], predictions[:10]):
    print(
        f"Actual: ${actual:.2f} | "
        f"Predicted: ${predicted:.2f}"
    )



# Save model and vectorizer
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(model, MODEL_DIR / "random_forest_model.pkl")
joblib.dump(vectorizer, MODEL_DIR / "random_forest_vectorizer.pkl")

print("\nRandom Forest model and vectorizer saved successfully!")