import os
import pandas as pd
from datasets import Dataset, DatasetDict
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments
)
import torch


# ---------------------------
# Load processed CSV dataset
# ---------------------------
def load_processed_dataset(processed_dir):
    train_path = os.path.join(processed_dir, "train.csv")
    val_path = os.path.join(processed_dir, "val.csv")
    test_path = os.path.join(processed_dir, "test.csv")

    train_df = pd.read_csv(train_path)
    valid_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)

    # MUST match your CSV column names
    train_df = train_df[["description", "label"]]
    valid_df = valid_df[["description", "label"]]
    test_df = test_df[["description", "label"]]

    dataset = DatasetDict({
        "train": Dataset.from_pandas(train_df),
        "validation": Dataset.from_pandas(valid_df),
        "test": Dataset.from_pandas(test_df)
    })

    return dataset


# ---------------------------
# Tokenizer function
# ---------------------------
def tokenize_function(examples, tokenizer):
    return tokenizer(
        examples["description"],   # FIXED COLUMN NAME
        truncation=True,
        padding="max_length",
        max_length=64
    )


# ---------------------------
# MAIN TRAINING FUNCTION
# ---------------------------
def main(processed_dir, output_dir):

    print("📦 Loading processed dataset...")
    dataset = load_processed_dataset(processed_dir)

    print("🔤 Loading DistilBERT tokenizer...")
    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")

    print("✂ Tokenizing dataset...")
    tokenized_dataset = dataset.map(
        lambda x: tokenize_function(x, tokenizer),
        batched=True
    )

    # DistilBERT expects integer labels
    num_labels = len(set(dataset["train"]["label"]))

    print("🤖 Loading DistilBERT model (Stage A: classifier head only)...")
    model = DistilBertForSequenceClassification.from_pretrained(
        "distilbert-base-uncased",
        num_labels=num_labels
    )

    # ---------------------------
    # FREEZE BERT LAYERS (Stage A)
    # ---------------------------
    for param in model.distilbert.parameters():
        param.requires_grad = False

    print("🚀 Starting Stage A training...")

    training_args = TrainingArguments(
        output_dir=output_dir,
        learning_rate=5e-4,
        per_device_train_batch_size=32,
        per_device_eval_batch_size=32,
        num_train_epochs=3,
        weight_decay=0.01,
        logging_steps=50,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        report_to="none"
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset["train"],
        eval_dataset=tokenized_dataset["validation"],
        tokenizer=tokenizer,
    )

    trainer.train()

    print(f"🎉 Stage A model saved at: {output_dir}")
    trainer.save_model(output_dir)


if __name__ == "__main__":
    main(
        processed_dir="/content/training/processed",
        output_dir="/content/training/models/stageA"
    )
