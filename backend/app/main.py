from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.upload import router as UploadRouter
from app.api.predict import router as PredictRouter

app = FastAPI(
    title="AI Transaction Categorisation API",
    description="Standalone ML-based transaction classification system",
    version="1.0.0"
)

# --- CORS (Allow React Frontend) ---
origins = [
    "http://localhost:3000",   # React local
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ROUTES ---
app.include_router(UploadRouter, prefix="/upload", tags=["Upload PDFs/CSVs"])
app.include_router(PredictRouter, prefix="/predict", tags=["Prediction"])

@app.get("/")
def home():
    return {"message": "AI Transaction Categorisation Backend Running ✔"}
