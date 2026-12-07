
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv(
        "DB_NAME",
        "employee_management"
    ),
}

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "dev-secret-key-change-me"
)

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "https://stupendous-tulumba-cad02c.netlify.app"
)

DEBUG = os.getenv(
    "FLASK_DEBUG", "false"
).lower() == "true"

TOKEN_MAX_AGE_SECONDS = 8 * 60 * 60
