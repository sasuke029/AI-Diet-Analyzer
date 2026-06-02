import torch
import pandas as pd
import transformers

from src.cv.data_loader import load_food101_data

train_data, test_data = load_food101_data()

print("Train size:", len(train_data))
print("Test size:", len(test_data))
print("Example class:", train_data.classes[0])