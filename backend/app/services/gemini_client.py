"""Google Gemini client wrapper and connection diagnostics."""

import time
from typing import Any

from google import genai
from google.genai import types

from app.config import get_settings

_FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-3.5-flash")


class GeminiNotConfiguredError(RuntimeError):
    """Raised when GEMINI_API_KEY is missing from backend environment."""


def get_gemini_client() -> genai.Client:
    """Create a Google GenAI client using the backend GEMINI_API_KEY."""
    settings = get_settings()
    if not settings.gemini_configured:
        raise GeminiNotConfiguredError(
            "GEMINI_API_KEY is not set in backend/.env. "
            "Add your Google Gemini API key to enable AI investigation."
        )
    return genai.Client(api_key=settings.gemini_api_key)


def generate_content_resilient(
    client: genai.Client,
    primary_model: str,
    contents: Any,
    config: types.GenerateContentConfig | None = None,
) -> Any:
    """Call Gemini with short retry + fallback model on transient 503/429 spikes."""
    candidate_models = [primary_model] + [
        m for m in _FALLBACK_MODELS if m != primary_model
    ]
    last_exc: Exception | None = None

    for model_name in candidate_models:
        for attempt in range(2):
            try:
                return client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config,
                )
            except Exception as exc:
                last_exc = exc
                msg = str(exc)
                if "503" in msg or "429" in msg or "UNAVAILABLE" in msg:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise

    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Gemini generation failed without an exception.")


def test_gemini_connection() -> dict[str, str | bool]:
    """Run a minimal live prompt against Gemini to verify API connectivity."""
    settings = get_settings()
    client = get_gemini_client()
    response = generate_content_resilient(
        client=client,
        primary_model=settings.gemini_model,
        contents="Reply with exactly: GEMINI_OK",
    )
    reply_text = (response.text or "").strip()
    return {
        "connected": True,
        "model": settings.gemini_model,
        "reply": reply_text,
    }
