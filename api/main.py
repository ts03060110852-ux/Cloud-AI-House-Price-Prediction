
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "model" / "house_price_model_compressed.pkl"
DATASET_PATH = BASE_DIR / "dataset" / "cleaned_house_prices.csv"


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Pakistan House Price Prediction API",
    description="Cloud AI Model Endpoint and Inference Serving",
    version="1.0.0"
)


# ==========================================
# API PATH NORMALIZATION FOR VERCEL
# ==========================================

@app.middleware("http")
async def normalize_api_path(request: Request, call_next):

    path = request.scope["path"]

    if path == "/api":
        request.scope["path"] = "/"

    elif path.startswith("/api/"):
        request.scope["path"] = path[4:]

    response = await call_next(request)

    return response


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# LOAD MODEL AND DATASET
# ==========================================

model = None
dataset = None
model_error = None


try:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    print("Random Forest AI Model Loaded Successfully!")


except Exception as e:
    model_error = str(e)
    print("MODEL LOADING ERROR:", model_error)


try:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {DATASET_PATH}"
        )

    dataset = pd.read_csv(DATASET_PATH)

    print("Pakistan House Price Dataset Loaded Successfully!")


except Exception as e:
    print("DATASET LOADING ERROR:", str(e))


# ==========================================
# INPUT DATA MODEL
# ==========================================

class HouseDetails(BaseModel):

    location: str = Field(..., min_length=1)
    city: str = Field(..., min_length=1)
    baths: int = Field(..., ge=0)
    purpose: str = Field(..., min_length=1)
    bedrooms: int = Field(..., ge=0)
    Area_in_Marla: float = Field(..., gt=0)


# ==========================================
# HOME ROUTE
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Pakistan House Price Prediction API is running!",
        "status": "success",
        "docs": "/docs",
        "health": "/health"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "dataset_loaded": dataset is not None,
        "model_error": model_error
    }


# ==========================================
# METADATA ROUTE
# ==========================================

@app.get("/metadata")
def metadata():

    if dataset is None:
        raise HTTPException(
            status_code=500,
            detail="Dataset is not loaded."
        )

    required_columns = [
        "location",
        "city",
        "purpose"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in dataset.columns
    ]

    if missing_columns:
        raise HTTPException(
            status_code=500,
            detail=f"Missing dataset columns: {missing_columns}"
        )

    return {
        "locations": sorted(
            dataset["location"].dropna().astype(str).unique().tolist()
        ),
        "cities": sorted(
            dataset["city"].dropna().astype(str).unique().tolist()
        ),
        "purposes": sorted(
            dataset["purpose"].dropna().astype(str).unique().tolist()
        )
    }


# ==========================================
# HOUSE PRICE PREDICTION
# ==========================================

@app.post("/predict")
def predict_price(house: HouseDetails):

    if model is None:
        raise HTTPException(
            status_code=500,
            detail="AI model is not loaded."
        )

    try:

        input_data = pd.DataFrame([{
            "location": house.location,
            "city": house.city,
            "baths": house.baths,
            "purpose": house.purpose,
            "bedrooms": house.bedrooms,
            "Area_in_Marla": house.Area_in_Marla
        }])

        prediction = model.predict(input_data)

        predicted_price = float(prediction[0])

        return {
            "status": "success",
            "predicted_price": predicted_price,
            "currency": "PKR",
            "formatted_price": f"PKR {predicted_price:,.0f}"
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction Error: {str(e)}"
        )


# ==========================================
# API INFORMATION
# ==========================================

@app.get("/info")
def api_info():

    return {
        "project": "Pakistan House Price Prediction",
        "framework": "FastAPI",
        "model": "Random Forest",
        "model_loaded": model is not None,
        "dataset_loaded": dataset is not None,
        "version": "1.0.0"
    }
