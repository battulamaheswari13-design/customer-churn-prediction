import os
import random
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from ml.preprocessing import build_preprocessor, FEATURE_COLUMNS
from ml.evaluate import evaluate_model


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "customer_churn.csv"
MODEL_PATH = ROOT / "models" / "churn_model.pkl"


def generate_synthetic_dataset(rows=1400):
    rng = np.random.default_rng(42)
    random.seed(42)
    genders = ["Male", "Female"]
    yes_no = ["Yes", "No"]
    contracts = ["Month-to-month", "One year", "Two year"]
    payments = ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"]
    internet = ["DSL", "Fiber optic", "No"]
    records = []
    for i in range(rows):
        tenure = int(rng.integers(0, 73))
        contract = random.choice(contracts)
        internet_service = random.choice(internet)
        monthly = round(float(rng.uniform(18, 118)), 2)
        if internet_service == "No":
            monthly = round(float(rng.uniform(18, 32)), 2)
        total = round(monthly * tenure * float(rng.uniform(0.85, 1.05)), 2)
        risk = (
            (contract == "Month-to-month") * 0.24
            + (internet_service == "Fiber optic") * 0.18
            + (tenure < 12) * 0.20
            + (monthly > 80) * 0.12
            + (random.choice(payments) == "Electronic check") * 0.10
            + float(rng.uniform(-0.18, 0.18))
        )
        churn = "Yes" if risk > 0.47 else "No"
        records.append({
            "customer_id": f"CUST-{i + 1:05d}",
            "gender": random.choice(genders),
            "senior_citizen": int(rng.random() < 0.16),
            "partner": random.choice(yes_no),
            "dependents": random.choice(yes_no),
            "tenure": tenure,
            "phone_service": random.choice(yes_no),
            "internet_service": internet_service,
            "online_security": random.choice(yes_no),
            "tech_support": random.choice(yes_no),
            "contract": contract,
            "payment_method": random.choice(payments),
            "monthly_charges": monthly,
            "total_charges": total,
            "churn": churn,
        })
    return pd.DataFrame(records)


def train_and_save(data_path=DATA_PATH, model_path=MODEL_PATH):
    if not data_path.exists():
        data_path.parent.mkdir(parents=True, exist_ok=True)
        generate_synthetic_dataset().to_csv(data_path, index=False)
    data = pd.read_csv(data_path)
    required = set(FEATURE_COLUMNS + ["churn"])
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Dataset missing columns: {sorted(missing)}")
    data = data.drop_duplicates(subset=["customer_id"]).dropna(subset=FEATURE_COLUMNS + ["churn"])
    data["churn"] = data["churn"].map({"Yes": 1, "No": 0})
    if data["churn"].isna().any():
        raise ValueError("Churn column must contain only Yes or No.")
    X_train, X_test, y_train, y_test = train_test_split(
        data[FEATURE_COLUMNS], data["churn"], test_size=0.25, random_state=42, stratify=data["churn"]
    )
    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=8, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=180, random_state=42, n_jobs=-1),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42),
    }
    results = {}
    fitted = {}
    for name, classifier in candidates.items():
        model = Pipeline([("preprocessor", build_preprocessor()), ("classifier", classifier)])
        model.fit(X_train, y_train)
        results[name] = evaluate_model(model, X_test, y_test)
        fitted[name] = model
    best_name = max(results, key=lambda name: results[name]["roc_auc"])
    model_path.parent.mkdir(parents=True, exist_ok=True)
    artifact = {
        "model": fitted[best_name],
        "best_model": best_name,
        "metrics": results,
        "feature_columns": FEATURE_COLUMNS,
        "trained_rows": len(data),
    }
    joblib.dump(artifact, model_path)
    return artifact


if __name__ == "__main__":
    print(train_and_save())

