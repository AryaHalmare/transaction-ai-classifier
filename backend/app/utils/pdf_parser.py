import pdfplumber
import io
import re

def extract_from_pdf(pdf_bytes):
    transactions = []

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()

            if not text:
                continue

            lines = text.split("\n")

            for line in lines:
                # Basic filtering for lines containing transaction text
                if any(keyword in line.lower() for keyword in [
                    "upi", "gpay", "phonepe", "credit", "debit",
                    "amazon", "swiggy", "zomato", "fuel", "petrol",
                    "shop", "store", "payment", "txn", "transaction"
                ]):
                    clean_line = re.sub(r"\s+", " ", line).strip()
                    transactions.append(clean_line)

    return transactions
