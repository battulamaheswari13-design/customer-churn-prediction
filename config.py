import os
from datetime import timedelta


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "development-only-change-this-key")
    DATABASE = os.path.join(BASE_DIR, "database", "churn.db")
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "data", "uploads")
    MODEL_PATH = os.path.join(BASE_DIR, "models", "churn_model.pkl")
    DATASET_PATH = os.path.join(BASE_DIR, "data", "customer_churn.csv")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

