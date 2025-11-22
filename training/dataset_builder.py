# training/dataset_builder.py
import pandas as pd
import json
import os
from sklearn.model_selection import train_test_split

DEFAULT_CSV = "training/data/transactions_50k.csv"
OUT_DIR = "training/processed"

def build_and_save(csv_path=DEFAULT_CSV, out_dir=OUT_DIR, random_state=42, test_size=0.10, val_size=0.10):
    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(csv_path)

    # Expect columns: description, weak_label (adapt if your CSV differs)
    if 'description' not in df.columns and 'description' not in df.columns:
        # If your csv uses 'description' column as earlier scripts did.
        # Fallback: check columns for similar names
        possible = [c for c in df.columns if c.lower() in ['description','narration','details','merchant','transaction']]
        if not possible:
            raise ValueError("CSV must contain a 'description' or similar text field. Found columns: " + ",".join(df.columns))
        df = df.rename(columns={possible[0]: 'description'})

    if 'weak_label' not in df.columns:
        # If your csv has 'weak_label' under another name, adjust here.
        raise ValueError("CSV must contain 'weak_label' column (heuristic labels).")

    df = df[['description','weak_label']].dropna().reset_index(drop=True)

    # Basic cleanup
    df['description'] = df['description'].astype(str).str.strip()
    df['weak_label'] = df['weak_label'].astype(str).str.strip()

    # Build label map (sorted for reproducibility)
    labels = sorted(df['weak_label'].unique().tolist())
    label2id = {label: idx for idx,label in enumerate(labels)}
    id2label = {v:k for k,v in label2id.items()}

    # Save label map
    with open(os.path.join(out_dir, "label_map.json"), "w", encoding="utf-8") as f:
        json.dump({"label2id":label2id, "id2label":id2label}, f, indent=2, ensure_ascii=False)

    # Map to numeric
    df['label'] = df['weak_label'].map(label2id)

    # Stratified split: train / temp
    train_df, temp_df = train_test_split(df, test_size=(test_size+val_size), stratify=df['label'], random_state=random_state)
    # temp split into val & test
    val_frac = val_size / (test_size + val_size)
    val_df, test_df = train_test_split(temp_df, test_size=(1 - val_frac), stratify=temp_df['label'], random_state=random_state)

    # Save as CSVs for quick inspection and for datasets usage
    train_df.to_csv(os.path.join(out_dir, "train.csv"), index=False)
    val_df.to_csv(os.path.join(out_dir, "val.csv"), index=False)
    test_df.to_csv(os.path.join(out_dir, "test.csv"), index=False)

    print(f"Saved processed datasets to {out_dir}")
    print("Label map:", label2id)
    print("Train/Val/Test sizes:", len(train_df), len(val_df), len(test_df))

if __name__ == "__main__":
    build_and_save()
