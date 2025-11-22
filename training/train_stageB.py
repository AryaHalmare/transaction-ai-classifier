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
# Load processed dataset
# ---------------------------
def load_processed_dataset(processed_dir):
    train_path = os.path.join(processed_dir, "train.csv")
    val_path = os.path.join(processed_dir, "val.csv")
    test_path = os.path.join(processed_dir, "test.csv")

    train_df = pd.read_csv(train_path)
    valid_df = pd.read_csv(val_path)
    test_df = pd.read_csv(test_path)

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
# Tokenization
# ---------------------------
def tokenize_function(batch, tokenizer):
    return tokenizer(
        batch["description"],      # FIXED COLUMN NAME
        truncation=True,
        padding="max_length",
        max_length=64
    )


# ---------------------------
# MAIN
# ---------------------------
def main(processed_dir, stageA_model_dir, output_dir):

    print("📦 Loading processed dataset...")
    dataset = load_processed_dataset(processed_dir)

    print("🔤 Loading tokenizer...")
    tokenizer = DistilBertTokenizerFast.from_pretrained("distilbert-base-uncased")

    print("✂ Tokenizing dataset...")
    tokenized_dataset = dataset.map(
        lambda x: tokenize_function(x, tokenizer),
        batched=True
    )

    num_labels = len(set(dataset["train"]["label"]))

    print("🤖 Loading Stage A model (now unfreezing full BERT)...")
    model = DistilBertForSequenceClassification.from_pretrained(
        stageA_model_dir,
        num_labels=num_labels
    )

    # UNFREEZE EVERYTHING (Stage B)
    for param in model.distilbert.parameters():
        param.requires_grad = True

    print("🔥 Stage B fine-tuning started...")

    training_args = TrainingArguments(
        output_dir=output_dir,
        learning_rate=3e-5,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        num_train_epochs=2,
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

    print(f"🎉 Stage B (final model) saved at: {output_dir}")
    trainer.save_model(output_dir)


if __name__ == "__main__":
    main(
        processed_dir="/content/training/processed",
        stageA_model_dir="/content/training/models/stageA",
        output_dir="/content/training/models/final_model"
    )
