from sklearn.model_selection import train_test_split

import torch
from model import PricePredictionNN

# Create the neural network
model = PricePredictionNN()

# Create one sample input with 5,000 features
sample_input = torch.randn(1, 5000)

# Pass the input through the network
prediction = model(sample_input)

print("Input shape:", sample_input.shape)
print("Output shape:", prediction.shape)
print("Predicted price:", prediction.item())


