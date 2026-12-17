
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
import pandas as pd
import joblib

# =====================================
# PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "model" / "house_price_model_compressed.pkl"
DATASET_PATH = BASE_DIR / "dataset" / "cleaned_house_prices.csv"

# =====================================
# FASTAPI APPLICATION
# =====================================

app = FastAPI(
    title="Pakistan House Price Prediction API",
    description="Cloud AI Model Endpoint and Inference Serving",
    version="1.0.0"
)

# =====================================
# CORS CONFIGURATION
# =====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================
# LOAD AI MODEL
# =====================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

model = joblib.load(MODEL_PATH)

# =====================================
# LOAD DATASET
# =====================================

if not DATASET_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

dataset = pd.read_csv(DATASET_PATH)

# =====================================
# INPUT VALIDATION
# =====================================

class HouseDetails(BaseModel):

    location: str = Field(min_length=1)
    city: str = Field(min_length=1)
    baths: int = Field(ge=0)
    purpose: str = Field(min_length=1)
    bedrooms: int = Field(ge=0)
    Area_in_Marla: float = Field(gt=0)


# =====================================
# HOME ENDPOINT
# =====================================

@app.get("/")
def home():

    return {
        "message": "Pakistan House Price Prediction API is running!",
        "project": "Cloud AI Model Endpoint and Inference Serving",
        "status": "Online"
    }


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_loaded": True
    }


# =====================================
# METADATA
# =====================================

@app.get("/metadata")
def metadata():

    return {
        "cities": sorted(dataset["city"].dropna().unique().tolist()),
        "purposes": sorted(dataset["purpose"].dropna().unique().tolist()),
        "message": "Available prediction categories"
    }


# =====================================
# PRICE PREDICTION
# =====================================

@app.post("/predict")
def predict_price(house: HouseDetails):

    try:

        input_data = pd.DataFrame([{
            "location": house.location.strip(),
            "city": house.city.strip(),
            "baths": house.baths,
            "purpose": house.purpose.strip(),
            "bedrooms": house.bedrooms,
            "Area_in_Marla": house.Area_in_Marla
        }])

        prediction = float(model.predict(input_data)[0])

        return {
            "success": True,
            "predicted_price_pkr": round(prediction, 2),
            "formatted_price": f"PKR {prediction:,.2f}",
            "currency": "PKR",
            "model": "Random Forest Regression"
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
