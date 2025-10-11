import os
import logging
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

logger = logging.getLogger(__name__)

EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("PASSWORD")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "60"))

# --- Configuration Validation ---
def validate_config():
    is_valid = True
    if not EMAIL or EMAIL == "your.email@gmail.com":
        logger.error("❌ CRITICAL: EMAIL is not configured. Please set it in your .env file.")
        is_valid = False

    if not PASSWORD or PASSWORD == "your_google_app_password":
        logger.error("❌ CRITICAL: PASSWORD is not configured. Use a Google App Password.")
        is_valid = False

    if not GROQ_API_KEY or GROQ_API_KEY == "gsk_xxxxx":
        logger.error("❌ CRITICAL: GROQ_API_KEY is not configured. Get one from console.groq.com.")
        is_valid = False

    if not is_valid:
        exit(1)

# Run validation on import
validate_config()