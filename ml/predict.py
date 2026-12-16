import os
import joblib
import pandas as pd

from ml.preprocessing import FEATURE_COLUMNS


def load_artifact(model_path):
    if not os.path.exists(model_path):
        raise FileNotFoundError("Model is unavailable. Run: python -m ml.train_model")
    return joblib.load(model_path)


def predict_customer(data, model_path):
    artifact = load_artifact(model_path)
    row = {column: data.get(column) for column in FEATURE_COLUMNS}
    frame = pd.DataFrame([row])
    probability = float(artifact["model"].predict_proba(frame)[0, 1])
    prediction = "Yes" if probability >= 0.5 else "No"
    risk = "High" if probability >= 0.70 else "Medium" if probability >= 0.40 else "Low"
    factors = explain_factors(data, probability)
    return {
        "prediction": prediction,
        "probability": probability,
        "risk_category": risk,
        "factors": factors,
        "actions": retention_actions(data, risk),
    }


def explain_factors(data, probability):
    factors = []
    if data.get("contract") == "Month-to-month":
        factors.append("Month-to-month contract increases switching risk.")
    if data.get("internet_service") == "Fiber optic":
        factors.append("Fiber optic customers show higher churn sensitivity.")
    if int(data.get("tenure", 0)) < 12:
        factors.append("Short tenure indicates weak customer attachment.")
    if float(data.get("monthly_charges", 0)) > 80:
        factors.append("High monthly charges increase price sensitivity.")
    if data.get("payment_method") == "Electronic check":
        factors.append("Electronic check users have elevated churn risk.")
    if not factors:
        factors.append("Current customer profile is relatively stable.")
    return factors


def retention_actions(data, risk):
    actions = []
    if data.get("contract") == "Month-to-month":
        actions.append("Offer a discounted annual contract with added benefits.")
    if float(data.get("monthly_charges", 0)) > 80:
        actions.append("Review the plan and offer a targeted value package.")
    if int(data.get("tenure", 0)) < 12:
        actions.append("Enroll the customer in an onboarding and loyalty program.")
    if data.get("tech_support") == "No":
        actions.append("Provide proactive technical support and a service check.")
    if risk == "High":
        actions.append("Escalate to a retention specialist within 24 hours.")
    if not actions:
        actions.append("Maintain engagement with personalized service updates.")
    return actions
