from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml" / "artifacts" / "malaria_risk_model.joblib"
DATABASE_PATH = BASE_DIR / "data" / "alerts.db"

SMS_PROVIDER = os.getenv("SMS_PROVIDER", "log").lower()  # log | twilio | rapidpro
SMS_FROM = os.getenv("SMS_FROM", "")

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")

RAPIDPRO_BASE_URL = os.getenv("RAPIDPRO_BASE_URL", "")
RAPIDPRO_API_TOKEN = os.getenv("RAPIDPRO_API_TOKEN", "")
