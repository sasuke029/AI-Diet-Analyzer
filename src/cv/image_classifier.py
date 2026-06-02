from PIL import Image
import torch
from torchvision import models, transforms


class FoodImageClassifier:
    def __init__(self):
        self.weights = models.ResNet18_Weights.DEFAULT
        self.model = models.resnet18(weights=self.weights)
        self.model.eval()

        self.preprocess = self.weights.transforms()
        self.categories = self.weights.meta["categories"]

    def predict(self, image_path):
        image = Image.open(image_path).convert("RGB")
        image_tensor = self.preprocess(image).unsqueeze(0)

        with torch.no_grad():
            outputs = self.model(image_tensor)
            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)

        top_prob, top_class = torch.max(probabilities, dim=0)

        return {
            "class_id": top_class.item(),
            "label": self.categories[top_class.item()],
            "confidence": round(top_prob.item() * 100, 2)
        }