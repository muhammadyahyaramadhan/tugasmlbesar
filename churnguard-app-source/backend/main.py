import os
from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from churn_features import RAW_INPUT_COLS
from churn_torch import load_churn_model, predict_proba

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / "artifacts" / "churn_model.pth"
PREP_PATH = BASE / "artifacts" / "churn_preprocessor.joblib"

app = FastAPI(title="ChurnGuard API", version="1.0.0")
origins = [x.strip() for x in os.getenv("FRONTEND_ORIGIN", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class CustomerInput(BaseModel):
    account_length: float = Field(..., ge=0, le=500)
    number_vmail_messages: float = Field(..., ge=0, le=1000)
    total_day_minutes: float = Field(..., ge=0, le=2000)
    total_day_calls: float = Field(..., ge=0, le=1000)
    total_day_charge: float = Field(..., ge=0, le=1000)
    total_eve_minutes: float = Field(..., ge=0, le=2000)
    total_eve_calls: float = Field(..., ge=0, le=1000)
    total_eve_charge: float = Field(..., ge=0, le=1000)
    total_night_minutes: float = Field(..., ge=0, le=2000)
    total_night_calls: float = Field(..., ge=0, le=1000)
    total_night_charge: float = Field(..., ge=0, le=1000)
    total_intl_minutes: float = Field(..., ge=0, le=1000)
    total_intl_calls: float = Field(..., ge=0, le=1000)
    total_intl_charge: float = Field(..., ge=0, le=1000)
    customer_service_calls: float = Field(..., ge=0, le=100)
    international_plan: str = Field(..., pattern="^(Yes|No)$")
    voice_mail_plan: str = Field(..., pattern="^(Yes|No)$")

def artifacts_ready():
    return MODEL_PATH.exists() and PREP_PATH.exists()

@app.get("/")
def root():
    return {"app": "ChurnGuard API", "status": "online", "model_ready": artifacts_ready()}

@app.get("/health")
def health():
    return {"status": "ok", "model_ready": artifacts_ready()}

@app.post("/predict")
def predict(data: CustomerInput):
    if not artifacts_ready():
        raise HTTPException(status_code=503, detail="Model belum tersedia. Letakkan churn_model.pth dan churn_preprocessor.joblib di backend/artifacts/.")
    try:
        payload = {
            "Account length": data.account_length,
            "Number vmail messages": data.number_vmail_messages,
            "Total day minutes": data.total_day_minutes,
            "Total day calls": data.total_day_calls,
            "Total day charge": data.total_day_charge,
            "Total eve minutes": data.total_eve_minutes,
            "Total eve calls": data.total_eve_calls,
            "Total eve charge": data.total_eve_charge,
            "Total night minutes": data.total_night_minutes,
            "Total night calls": data.total_night_calls,
            "Total night charge": data.total_night_charge,
            "Total intl minutes": data.total_intl_minutes,
            "Total intl calls": data.total_intl_calls,
            "Total intl charge": data.total_intl_charge,
            "Customer service calls": data.customer_service_calls,
            "International plan": data.international_plan,
            "Voice mail plan": data.voice_mail_plan,
        }
        frame = pd.DataFrame([{c: payload[c] for c in RAW_INPUT_COLS}])
        preprocessor = joblib.load(PREP_PATH)
        model, checkpoint = load_churn_model(str(MODEL_PATH))
        transformed = preprocessor.transform(frame).astype("float32")
        probability = float(predict_proba(model, transformed)[0])
        threshold = float(checkpoint.get("threshold", 0.5))
        risk = "Tinggi" if probability >= 0.70 else "Sedang" if probability >= 0.40 else "Rendah"
        return {
            "prediction": "Churn" if probability >= threshold else "Tidak Churn",
            "probability": round(probability, 4),
            "probability_percent": round(probability * 100, 2),
            "threshold": threshold,
            "risk": risk,
            "model_version": checkpoint.get("model_version", "unknown"),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Gagal menjalankan prediksi: {type(exc).__name__}: {exc}")
