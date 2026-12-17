
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pathlib import Path
import pandas as pd
import joblib

# ==========================================
# 1. PROJECT PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "model" / "house_price_model_compressed.pkl"

DATASET_PATH = BASE_DIR / "dataset" / "cleaned_house_prices.csv"


# ==========================================
# 2. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Pakistan House Price Prediction API",
    description="Cloud AI Model Endpoint and Inference Serving",
    version="1.0.0"
)


# ==========================================
# 3. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# 4. LOAD TRAINED AI MODEL
# ==========================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"AI model not found: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)

print("Random Forest AI Model Loaded Successfully!")


# ==========================================
# 5. LOAD CLEANED DATASET
# ==========================================

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

dataset = pd.read_csv(DATASET_PATH)

print("Pakistan House Price Dataset Loaded Successfully!")


# ==========================================
# 6. INPUT DATA VALIDATION
# ==========================================

class HouseDetails(BaseModel):

    location: str = Field(min_length=1)

    city: str = Field(min_length=1)

    baths: int = Field(ge=0)

    purpose: str = Field(min_length=1)

    bedrooms: int = Field(ge=0)

    Area_in_Marla: float = Field(gt=0)


# ==========================================
# 7. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "success": True,
        "message": "Pakistan House Price Prediction API is running!",
        "project": "Cloud AI Model Endpoint and Inference Serving",
        "status": "Online",
        "model": "Random Forest Regression"
    }


# ==========================================
# 8. HEALTH CHECK ENDPOINT
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_loaded": True,
        "dataset_loaded": True
    }


# ==========================================
# 9. AVAILABLE CITIES AND PURPOSES
# ==========================================

@app.get("/metadata")
def metadata():

    return {
        "cities": sorted(
            dataset["city"].dropna().unique().tolist()
        ),

        "purposes": sorted(
            dataset["purpose"].dropna().unique().tolist()
        ),

        "message": "Available prediction categories"
    }


# ==========================================
# 10. HOUSE PRICE PREDICTION
# ==========================================

@app.post("/predict")
def predict_price(house: HouseDetails):

    try:

        # Prepare input for trained model

        input_data = pd.DataFrame([{

            "location": house.location.strip(),

            "city": house.city.strip(),

            "baths": house.baths,

            "purpose": house.purpose.strip(),

            "bedrooms": house.bedrooms,

            "Area_in_Marla": house.Area_in_Marla

        }])

        # Generate AI Prediction

        prediction = float(
            model.predict(input_data)[0]
        )

        # Return prediction response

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


# ==========================================
# 11. API INFORMATION
# ==========================================

@app.get("/info")
def api_info():

    return {

        "project": "Pakistan House Price Prediction",

        "technology": "FastAPI",

        "machine_learning": "Random Forest Regression",

        "inference": "Real-Time",

        "currency": "PKR",

        "deployment": "Vercel Cloud Platform"

    }
