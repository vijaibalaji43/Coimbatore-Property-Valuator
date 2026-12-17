import os
import joblib
import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1", tags=["Valuation Engine"])

MODEL_PATH = "models/coimbatore_valuation_model.pkl"

# Baseline fallback rates per sqft for Coimbatore market if locality is missing
TYPE_DEFAULT_RATES = {
    "apartment": 4500.0,
    "villa": 5500.0,
    "plot": 3500.0,
    "commercial": 6500.0,
}

if os.path.exists(MODEL_PATH):
    artifact = joblib.load(MODEL_PATH)
    pipeline = artifact["pipeline"]
    locality_type_rates = artifact.get("locality_type_rates", {})
else:
    pipeline = None
    locality_type_rates = {}


class PropertyValuationRequest(BaseModel):
    area_sqft: float
    bhk: int = 2
    locality: str
    property_type: str = "Apartment"


class PropertyValuationResponse(BaseModel):
    estimated_price_inr: float
    formatted_price: str
    price_per_sqft: float
    locality: str
    property_type: str


def format_inr(amount: float) -> str:
    if amount >= 10_000_000:
        return f"₹{amount / 10_000_000:.2f} Cr"
    elif amount >= 100_000:
        return f"₹{amount / 100_000:.2f} Lakhs"
    else:
        return f"₹{amount:,.2f}"


@router.post("/predict-price", response_model=PropertyValuationResponse)
def predict_property_price(payload: PropertyValuationRequest):
    if not pipeline:
        raise HTTPException(status_code=500, detail="Model artifact not found.")

    loc_key = payload.locality.strip().lower()
    prop_key = payload.property_type.strip().lower()

    # Match normalized locality and type keys
    default_rate = TYPE_DEFAULT_RATES.get(prop_key, 4500.0)
    loc_rate = locality_type_rates.get((loc_key, prop_key), default_rate)

    input_data = pd.DataFrame(
        [
            {
                "area_sqft": payload.area_sqft,
                "bhk": payload.bhk,
                "locality_median_rate": loc_rate,
                "locality": loc_key,
                "property_type": prop_key,
            }
        ]
    )

    try:
        log_pred = pipeline.predict(input_data)[0]
        estimated_price = float(np.expm1(log_pred))

        return PropertyValuationResponse(
            estimated_price_inr=round(estimated_price, 2),
            formatted_price=format_inr(estimated_price),
            price_per_sqft=round(estimated_price / payload.area_sqft, 2),
            locality=payload.locality,
            property_type=payload.property_type,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Inference failed: {str(e)}")