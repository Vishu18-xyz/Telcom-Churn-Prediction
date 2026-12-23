from pathlib import Path

import joblib
import pandas as pd
import xgboost as xgb
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).parent
saved = joblib.load(BASE / "churn_model.joblib")
app = FastAPI(title="Churn Predictor")


class Customer(BaseModel):
    SeniorCitizen: int = Field(ge=0, le=1)
    tenure: int = Field(ge=0, le=72)
    MonthlyCharges: float = Field(ge=0, le=200)
    gender: str
    Partner: str
    Dependents: str
    PhoneService: str
    MultipleLines: str
    InternetService: str
    OnlineSecurity: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    StreamingTV: str
    StreamingMovies: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str


def reasons(data):
    """How much each answer pushed the risk up or down (SHAP values)."""
    prepare, model = saved["model"]["prepare"], saved["model"]["xgb"]
    values = model.get_booster().predict(
        xgb.DMatrix(prepare.transform(data)), pred_contribs=True)[0][:-1]
    totals = {}
    for encoded, value in zip(prepare.get_feature_names_out(), values):
        name = encoded.split("__")[1].split("_")[0]
        totals[name] = totals.get(name, 0) + float(value)
    top = sorted(totals.items(), key=lambda t: abs(t[1]), reverse=True)[:5]
    return [{"field": k, "value": str(data[k].iloc[0]), "impact": v} for k, v in top]


@app.get("/options")
def options():
    return saved["options"]


@app.post("/predict")
def predict(customer: Customer):
    row = customer.model_dump()
    for name, allowed in saved["options"].items():
        if row[name] not in allowed:
            raise HTTPException(422, f"{name} must be one of {allowed}")
    data = pd.DataFrame([row])[saved["columns"]]
    prob = float(saved["model"].predict_proba(data)[0, 1])
    return {"probability": prob, "threshold": saved["threshold"],
            "high_risk": prob >= saved["threshold"], "reasons": reasons(data)}


# Keep this last so it does not hide the routes above
app.mount("/", StaticFiles(directory=BASE / "frontend", html=True), name="static")
