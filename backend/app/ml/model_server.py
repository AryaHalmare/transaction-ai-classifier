import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
from app.ml.preprocess import clean_text
import os
import json

# Path to saved model (resolve relative to this file so uvicorn cwd doesn't matter)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "..", "models", "final_model")
MODEL_PATH = os.path.normpath(MODEL_PATH)

# Load labels from training label_map.json to ensure they match
LABEL_MAP_PATH = os.path.join(BASE_DIR, "..", "..", "training", "processed", "label_map.json")
try:
    with open(LABEL_MAP_PATH, "r", encoding="utf-8") as f:
        label_map = json.load(f)
    # Create ordered list of labels based on id2label mapping
    num_labels = len(label_map["id2label"])
    LABELS = [label_map["id2label"][str(i)] for i in range(num_labels)]
except (FileNotFoundError, KeyError, json.JSONDecodeError):
    # Fallback to hardcoded labels if file not found (shouldn't happen in production)
    LABELS = [
        "Bills & Utilities", "Entertainment", "Food Delivery", "Fuel",
        "Groceries", "Medical", "Other", "Person Transfer",
        "Rent", "Salary", "Shopping", "Travel"
    ]

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load tokenizer + model
tokenizer = DistilBertTokenizer.from_pretrained(MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
model.to(device)
model.eval()


def predict_category(text: str):
    text = clean_text(text)

    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
    inputs = {key: value.to(device) for key, value in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probabilities = torch.softmax(logits, dim=1)

    confidence, predicted_class = torch.max(probabilities, dim=1)

    return LABELS[predicted_class], confidence.item()
