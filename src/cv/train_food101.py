import torch
import torch.nn as nn
import torch.optim as optim
import random

from torch.utils.data import DataLoader, Subset
from torchvision.datasets import Food101
from torchvision import models, transforms


def train_food101():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("Using device:", device)

    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    train_data = Food101(
        root="data",
        split="train",
        download=False,
        transform=transform
    )

    test_data = Food101(
        root="data",
        split="test",
        download=False,
        transform=transform
    )

    random.seed(42)

    train_indices = random.sample(range(len(train_data)), 5000)
    test_indices = random.sample(range(len(test_data)), 1000)

    train_subset = Subset(train_data, train_indices)
    test_subset = Subset(test_data, test_indices)

   
    train_loader = DataLoader(
        train_subset,
        batch_size=32,
        shuffle=True
    )

    test_loader = DataLoader(
        test_subset,
        batch_size=32,
        shuffle=False
    )

    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)

    # Replace final layer for 101 food classes
    model.fc = nn.Linear(model.fc.in_features, 101)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.0001)

    epochs = 3

    for epoch in range(epochs):
        model.train()
        total_loss = 0

        for images, labels in train_loader:
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()

            outputs = model(images)
            loss = criterion(outputs, labels)

            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        print(f"Epoch [{epoch + 1}/{epochs}], Loss: {total_loss / len(train_loader):.4f}")

    # Evaluation
    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            labels = labels.to(device)

            outputs = model(images)
            _, predicted = torch.max(outputs, 1)

            total += labels.size(0)
            correct += (predicted == labels).sum().item()

    accuracy = 100 * correct / total
    print(f"Test Accuracy: {accuracy:.2f}%")

    torch.save(model.state_dict(), "models/food101_resnet18.pth")
    print("Model saved to models/food101_resnet18.pth")


if __name__ == "__main__":
    train_food101()