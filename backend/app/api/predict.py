from fastapi import APIRouter
from app.schemas.predict_schema import PredictionInput
from app.ml.model_server import predict_category

router = APIRouter()

@router.post("/")
async def predict(data: PredictionInput):
    category, confidence = predict_category(data.text)
    return {
        "transaction": data.text,
        "predicted_category": category,
        "confidence": float(confidence)
    }
