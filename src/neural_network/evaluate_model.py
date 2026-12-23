import torch
import numpy as np

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error, r2_score

from model import PricePredictionNN
from prepare_data import X_test_tensor, y_test_tensor

# Load the trained neural network
model = PricePredictionNN()

model.load_state_dict(
    torch.load(
        "models/neural_network_model.pth",
        map_location="cpu"
    )
)

# Switch to evaluation mode
model.eval()

# Generate predictions
with torch.no_grad():
    predictions = model(X_test_tensor)

# Convert tensors into NumPy arrays
actual_prices = y_test_tensor.numpy().flatten()
predicted_prices = predictions.numpy().flatten()

# Calculate evaluation metrics
mae = mean_absolute_error(actual_prices, predicted_prices)

rmse = np.sqrt(
    mean_squared_error(actual_prices, predicted_prices)
)

r2 = r2_score(actual_prices, predicted_prices)

print("\nNeural Network Evaluation")
print("-------------------------")
print(f"MAE:  ${mae:.2f}")
print(f"RMSE: ${rmse:.2f}")
print(f"R2 Score: {r2:.4f}")

print("\nActual Price vs Predicted Price")
print("--------------------------------")

for actual, predicted in zip(actual_prices, predicted_prices):
    print(f"Actual: ${actual:.2f} | Predicted: ${predicted:.2f}")