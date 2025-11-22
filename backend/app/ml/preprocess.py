import re

def clean_text(text: str) -> str:
    text = text.lower()

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    # Remove special characters
    text = re.sub(r"[^a-zA-Z0-9 ]", "", text)

    return text.strip()
