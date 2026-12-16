from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NUMERIC_FEATURES = ["senior_citizen", "tenure", "monthly_charges", "total_charges"]
CATEGORICAL_FEATURES = [
    "gender", "partner", "dependents", "phone_service", "internet_service",
    "online_security", "tech_support", "contract", "payment_method",
]
FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def build_preprocessor():
    return ColumnTransformer(
        [
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )

