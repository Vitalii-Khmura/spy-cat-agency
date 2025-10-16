import os
from pathlib import Path
from typing import Iterable

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def validate_env(required_keys: Iterable[str]) -> None:
    missing = [k for k in required_keys if not os.getenv(k)]
    if missing:
        raise RuntimeError("Missing required env: " + ", ".join(missing))


# Validate required envs
validate_env(["DJANGO_SECRET_KEY"])


# Exposed env values (simple and centralized)
DJANGO_SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
DEBUG = os.getenv("DEBUG", "true").lower()
ALLOWED_HOSTS = [h for h in os.getenv("ALLOWED_HOSTS", "").split(",") if h]

# TheCatAPI
CAT_API_BASE_URL = os.getenv("CAT_API_BASE_URL", "https://api.thecatapi.com")
CAT_API_BREEDS_PATH = os.getenv("CAT_API_BREEDS_PATH", "/v1/breeds")
CAT_API_TIMEOUT_SECONDS = int(os.getenv("CAT_API_TIMEOUT_SECONDS", "10"))
CAT_API_BREEDS_TTL_SECONDS = int(os.getenv("CAT_API_BREEDS_TTL_SECONDS", "1800"))


