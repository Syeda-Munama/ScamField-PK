"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

_BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings:
    """Runtime settings for the ScamField PK backend."""

    def __init__(self) -> None:
        # Reload .env if present so local key updates take effect cleanly
        load_dotenv(_BACKEND_DIR / ".env", override=True)
        self.app_name: str = "ScamField PK API"
        self.app_version: str = "0.3.0"
        self.frontend_origin: str = os.getenv(
            "FRONTEND_ORIGIN", "http://localhost:3000"
        )
        self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
        self.gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
        self.safe_browsing_api_key: str = os.getenv(
            "GOOGLE_SAFE_BROWSING_API_KEY", ""
        ).strip()

    @property
    def gemini_configured(self) -> bool:
        return bool(self.gemini_api_key)

    @property
    def safe_browsing_configured(self) -> bool:
        return bool(self.safe_browsing_api_key)


def get_settings() -> Settings:
    return Settings()
