import pandas as pd
import io

def extract_from_csv(csv_bytes):
    df = pd.read_csv(io.BytesIO(csv_bytes))

    # Detect possible column names
    possible_columns = ["description", "narration", "details", "merchant", "transaction"]

    for col in possible_columns:
        if col in df.columns:
            return df[col].dropna().tolist()

    # If unknown format, return all text columns
    text_cols = df.select_dtypes(include=["object"]).columns
    combined = df[text_cols].astype(str).values.flatten().tolist()

    return combined
