from torchvision.datasets import Food101
from torchvision import transforms

def load_food101_data():
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor()
    ])

    train_data = Food101(
        root="data",
        split="train",
        download=True,
        transform=transform
    )

    test_data = Food101(
        root="data",
        split="test",
        download=True,
        transform=transform
    )

    return train_data, test_data