from fastapi import APIRouter, UploadFile, File
from app.utils.pdf_parser import extract_from_pdf
from app.utils.csv_parser import extract_from_csv
from app.ml.model_server import predict_category
from app.utils.storage import save_classified_transactions

router = APIRouter()

@router.post("/pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload PDF, extract transactions, classify each one, and store results.
    Returns classified transactions with predictions.
    """
    content = await file.read()
    # Extract raw transaction lines from PDF
    raw_transactions = extract_from_pdf(content)
    
    # Classify each transaction
    classified_transactions = []
    for transaction_text in raw_transactions:
        if transaction_text.strip():  # Skip empty lines
            category, confidence = predict_category(transaction_text)
            classified_transactions.append({
                "transaction": transaction_text,
                "predicted_category": category,
                "confidence": float(confidence)
            })
    
    # Store classified transactions
    source_name = file.filename or "pdf_upload"
    storage_path = save_classified_transactions(classified_transactions, source=source_name)
    
    return {
        "status": "success",
        "total_transactions": len(classified_transactions),
        "data": classified_transactions,
        "stored_at": storage_path
    }

@router.post("/csv")
async def upload_csv(file: UploadFile = File(...)):
    """
    Upload CSV, extract transactions, classify each one, and store results.
    Returns classified transactions with predictions.
    """
    content = await file.read()
    # Extract raw transaction lines from CSV
    raw_transactions = extract_from_csv(content)
    
    # Classify each transaction
    classified_transactions = []
    for transaction_text in raw_transactions:
        if transaction_text.strip():  # Skip empty lines
            category, confidence = predict_category(transaction_text)
            classified_transactions.append({
                "transaction": transaction_text,
                "predicted_category": category,
                "confidence": float(confidence)
            })
    
    # Store classified transactions
    source_name = file.filename or "csv_upload"
    storage_path = save_classified_transactions(classified_transactions, source=source_name)
    
    return {
        "status": "success",
        "total_transactions": len(classified_transactions),
        "data": classified_transactions,
        "stored_at": storage_path
    }
