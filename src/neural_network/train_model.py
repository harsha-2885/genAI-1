import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

from model import PricePredictionNN
from prepare_data import X_train_tensor, y_train_tensor

# 1. Create the neural network
model = PricePredictionNN()

# 2. Define the loss function
loss_function = nn.MSELoss()

# 3. Define the optimizer
optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.001
)

# 4. Prepare training batches
dataset = TensorDataset(X_train_tensor, y_train_tensor)

dataloader = DataLoader(
    dataset,
    batch_size=16,
    shuffle=True
)

# 5. Train the model
epochs = 30

for epoch in range(epochs):

    total_loss = 0

    for batch_X, batch_y in dataloader:

        # Clear previous gradients
        optimizer.zero_grad()

        # Forward propagation
        predictions = model(batch_X)

        # Calculate loss
        loss = loss_function(predictions, batch_y)

        # Backpropagation
        loss.backward()

        # Update weights
        optimizer.step()

        total_loss += loss.item()

    average_loss = total_loss / len(dataloader)

    print(
        f"Epoch [{epoch + 1}/{epochs}], "
        f"Loss: {average_loss:.4f}"
    )

# Save the trained model
torch.save(
    model.state_dict(),
    "models/neural_network_model.pth"
)

print("\nModel training completed!")
print("Model saved successfully!")