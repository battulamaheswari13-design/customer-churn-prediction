from datetime import datetime


REQUIRED_COLUMNS = [
    "customer_id", "gender", "senior_citizen", "partner", "dependents",
    "tenure", "phone_service", "internet_service", "online_security",
    "tech_support", "contract", "payment_method", "monthly_charges",
    "total_charges",
]


def validate_customer(data):
    errors = []
    if not data.get("customer_id"):
        errors.append("Customer ID is required.")
    if data.get("gender") not in ("Male", "Female"):
        errors.append("Gender must be Male or Female.")
    if str(data.get("senior_citizen")) not in ("0", "1"):
        errors.append("Senior citizen must be 0 or 1.")
    for field in ("partner", "dependents", "phone_service", "online_security", "tech_support"):
        if data.get(field) not in ("Yes", "No"):
            errors.append(f"{field.replace('_', ' ').title()} must be Yes or No.")
    if data.get("internet_service") not in ("DSL", "Fiber optic", "No"):
        errors.append("Invalid internet service.")
    if data.get("contract") not in ("Month-to-month", "One year", "Two year"):
        errors.append("Invalid contract type.")
    if data.get("payment_method") not in (
        "Electronic check", "Mailed check", "Bank transfer (automatic)",
        "Credit card (automatic)",
    ):
        errors.append("Invalid payment method.")
    try:
        tenure = int(data.get("tenure"))
        monthly = float(data.get("monthly_charges"))
        total = float(data.get("total_charges"))
        if tenure < 0 or monthly < 0 or total < 0:
            errors.append("Tenure and charges cannot be negative.")
    except (TypeError, ValueError):
        errors.append("Tenure and charges must be numeric.")
    return errors


def normalize_customer(data):
    normalized = dict(data)
    normalized["senior_citizen"] = int(normalized["senior_citizen"])
    normalized["tenure"] = int(normalized["tenure"])
    normalized["monthly_charges"] = float(normalized["monthly_charges"])
    normalized["total_charges"] = float(normalized["total_charges"])
    normalized["churn"] = normalized.get("churn", "No")
    return normalized

