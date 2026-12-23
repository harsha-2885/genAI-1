
import sys
from pathlib import Path

import joblib
import numpy as np
import torch
from sklearn.feature_extraction.text import HashingVectorizer

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "models"

NEURAL_NETWORK_DIR = PROJECT_ROOT / "src" / "neural_network"
sys.path.insert(0, str(NEURAL_NETWORK_DIR))

from model import PricePredictionNN


# --------------------------------------------------
# 2. MODEL WEIGHTS
# --------------------------------------------------

# Based on previously measured MAE values.
# Lower MAE receives a higher weight.
# These are provisional because the evaluation sample was small.

MODEL_WEIGHTS = {
    "random_forest": 0.3694,
    "xgboost": 0.3153,
    "neural_network": 0.3153
}


# --------------------------------------------------
# 3. LOAD SAVED MODELS
# --------------------------------------------------

print("Loading Ensemble Agent models...")

random_forest = joblib.load(
    MODEL_DIR / "random_forest_model.pkl"
)

random_forest_vectorizer = joblib.load(
    MODEL_DIR / "random_forest_vectorizer.pkl"
)

xgboost = joblib.load(
    MODEL_DIR / "xgboost_model.pkl"
)

xgboost_vectorizer = joblib.load(
    MODEL_DIR / "xgboost_vectorizer.pkl"
)

neural_network = PricePredictionNN()

neural_network.load_state_dict(
    torch.load(
        MODEL_DIR / "neural_network_model.pth",
        map_location="cpu"
    )
)

neural_network.eval()

# Must match the configuration used during neural network training.
neural_network_vectorizer = HashingVectorizer(
    n_features=5000,
    binary=True,
    norm=None,
    alternate_sign=False
)

print("All three models loaded successfully!")


# --------------------------------------------------
# 4. RANDOM FOREST PREDICTION
# --------------------------------------------------

def predict_random_forest(description):

    features = random_forest_vectorizer.transform(
        [description]
    )

    prediction = random_forest.predict(features)[0]

    return float(prediction)


# --------------------------------------------------
# 5. XGBOOST PREDICTION
# --------------------------------------------------

def predict_xgboost(description):

    features = xgboost_vectorizer.transform(
        [description]
    )

    prediction = xgboost.predict(features)[0]

    return float(prediction)


# --------------------------------------------------
# 6. NEURAL NETWORK PREDICTION
# --------------------------------------------------

def predict_neural_network(description):

    features = neural_network_vectorizer.transform(
        [description]
    )

    # Convert sparse matrix into a dense float32 tensor.
    features = features.toarray().astype(np.float32)

    input_tensor = torch.tensor(features)

    with torch.no_grad():

        prediction = neural_network(input_tensor)

    return float(prediction.item())


# --------------------------------------------------
# 7. ENSEMBLE PRICE PREDICTION
# --------------------------------------------------

def predict_ensemble_price(product_description):

    if not product_description or not product_description.strip():
        raise ValueError("Product description cannot be empty.")

    print("\nGenerating predictions from individual models...")

    # Get predictions from all three models.
    rf_price = predict_random_forest(product_description)

    xgb_price = predict_xgboost(product_description)

    nn_price = predict_neural_network(product_description)

    predictions = {
        "random_forest": rf_price,
        "xgboost": xgb_price,
        "neural_network": nn_price
    }

    # Exclude invalid non-positive predictions and
    # renormalize the weights of the remaining models.
    valid_predictions = {
        name: price
        for name, price in predictions.items()
        if np.isfinite(price) and price > 0
    }

    if not valid_predictions:
        raise ValueError("No valid positive model predictions.")

    valid_weight_total = sum(
        MODEL_WEIGHTS[name]
        for name in valid_predictions
    )

    final_price = sum(
        price * MODEL_WEIGHTS[name] / valid_weight_total
        for name, price in valid_predictions.items()
    )

    # Return all individual predictions and final result.
    return {
        "individual_predictions": predictions,
        "model_weights": MODEL_WEIGHTS.copy(),
        "used_models": list(valid_predictions.keys()),
        "predicted_market_price": round(final_price, 2)
    }


# --------------------------------------------------
# 8. TEST ENSEMBLE AGENT
# --------------------------------------------------

if __name__ == "__main__":

    product_description = """
    Samsung double door refrigerator with frost-free
    technology, 253 litres capacity and digital inverter.
    """

    result = predict_ensemble_price(product_description)

    print("\n========== ENSEMBLE PREDICTION ==========")

    for model_name, price in result["individual_predictions"].items():

        print(
            f"{model_name}: ${price:.2f}"
        )

    print("\nModel weights:")

    for model_name, weight in result["model_weights"].items():

        print(
            f"{model_name}: {weight:.4f}"
        )

    print("\nModels used:", result["used_models"])

    print(
        "\nFinal Ensemble Price:",
        f"${result['predicted_market_price']:.2f}"
    )

    print("\n=========================================")
