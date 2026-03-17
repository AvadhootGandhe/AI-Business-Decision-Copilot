import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


def get_google_api_key() -> str:
    key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError(
            "Missing GOOGLE_API_KEY (or GEMINI_API_KEY) environment variable."
        )
    return key


def get_hf_api_token() -> Optional[str]:
    """
    HuggingFace is optional – only needed for some NLP models.
    """
    return os.getenv("HUGGINGFACEHUB_API_TOKEN") or os.getenv("HF_API_TOKEN")


def get_db_path() -> str:
    """
    Uses the SQLite DB in the current project folder.
    """
    return os.getenv("BUSINESS_DB_PATH", "business_data.db")

