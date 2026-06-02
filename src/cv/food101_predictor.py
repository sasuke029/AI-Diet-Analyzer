import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms
from torchvision.datasets import Food101


class Food101Predictor:
    def __init__(self, model_path="models/food101_efficientnet_b0_best.pth"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Load class names
        dataset = Food101(root="data", split="train", download=False)
        self.classes = dataset.classes

        # Image preprocessing
        self.transform = transforms.Compose([
            transforms.Resize((256, 256)),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        # Load model
        self.model = models.efficientnet_b0(weights=None)
        self.model.classifier[1] = nn.Linear(
            self.model.classifier[1].in_features, 101
        )

        checkpoint = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])

        self.model.to(self.device)
        self.model.eval()

    def predict(self, image_path, top_k=5):
        image = Image.open(image_path).convert("RGB")
        image = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            outputs = self.model(image)
            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)

        top_probs, top_indices = torch.topk(probabilities, top_k)

        results = []
        for prob, idx in zip(top_probs, top_indices):
            results.append({
                "food": self.classes[idx.item()].replace("_", " "),
                "confidence": round(prob.item() * 100, 2)
            })

        return results