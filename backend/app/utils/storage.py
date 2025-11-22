import json
import os
from datetime import datetime
from typing import List, Dict

# Storage directory for classified transactions
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORAGE_DIR = os.path.join(BASE_DIR, "storage")
os.makedirs(STORAGE_DIR, exist_ok=True)


def save_classified_transactions(transactions: List[Dict], source: str = "unknown"):
    """
    Save classified transactions to a JSON file.
    
    Args:
        transactions: List of dicts with keys: 'transaction', 'predicted_category', 'confidence'
        source: Source of the transactions (e.g., 'pdf', 'csv', filename)
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"classified_{source}_{timestamp}.json"
    filepath = os.path.join(STORAGE_DIR, filename)
    
    data = {
        "source": source,
        "timestamp": datetime.now().isoformat(),
        "total_transactions": len(transactions),
        "transactions": transactions
    }
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    return filepath


def get_all_classified_transactions():
    """Get all stored classified transactions from all files."""
    all_transactions = []
    
    if not os.path.exists(STORAGE_DIR):
        return all_transactions
    
    for filename in os.listdir(STORAGE_DIR):
        if filename.startswith("classified_") and filename.endswith(".json"):
            filepath = os.path.join(STORAGE_DIR, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    all_transactions.extend(data.get("transactions", []))
            except (json.JSONDecodeError, IOError):
                continue
    
    return all_transactions

