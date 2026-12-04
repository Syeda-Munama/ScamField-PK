"""FastAPI entry point for ScamField PK backend."""

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.agent.investigator import (
    investigate_link,
    investigate_message,
    investigate_screenshot,
)
from app.config import get_settings
from app.schemas import (
    GeminiStatusResponse,
    GeminiTestResponse,
    HealthResponse,
    InvestigationReport,
    LinkScanRequest,
    MessageScanRequest,
)
from app.services.gemini_client import (
    GeminiNotConfiguredError,
    test_gemini_connection,
)
from app.services.image_validation import validate_screenshot_upload

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API for ScamField PK — AI-powered scam investigation platform "
        "for Pakistan."
    ),
)

# Allow requests from configured frontend origins (supports comma-separated URLs)
configured_origins = [
    origin.strip().rstrip("/")
    for origin in settings.frontend_origin.split(",")
    if origin.strip()
]
allowed_origins = list(
    dict.fromkeys(
        configured_origins
        + [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
    )
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    """Basic root endpoint confirming the API is reachable."""
    return {
        "service": settings.app_name,
        "tagline": "Don't get scammed. Let AI investigate first.",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    """Report server health and whether external API keys are configured."""
    current_settings = get_settings()
    return HealthResponse(
        status="ok",
        service="scamfield-pk-backend",
        version=current_settings.app_version,
        gemini_configured=current_settings.gemini_configured,
        safe_browsing_configured=current_settings.safe_browsing_configured,
    )


@app.get("/api/gemini/status", response_model=GeminiStatusResponse, tags=["Gemini"])
def gemini_status() -> GeminiStatusResponse:
    """Check whether GEMINI_API_KEY is configured on the backend."""
    current_settings = get_settings()
    if not current_settings.gemini_configured:
        return GeminiStatusResponse(
            gemini_configured=False,
            model=current_settings.gemini_model,
            message="GEMINI_API_KEY is missing in backend/.env.",
        )
    return GeminiStatusResponse(
        gemini_configured=True,
        model=current_settings.gemini_model,
        message="GEMINI_API_KEY is configured and ready to test.",
    )


@app.post("/api/gemini/test", response_model=GeminiTestResponse, tags=["Gemini"])
def gemini_test() -> GeminiTestResponse:
    """Run a minimal live Gemini prompt to verify API connectivity."""
    try:
        result = test_gemini_connection()
        return GeminiTestResponse(
            connected=bool(result["connected"]),
            model=str(result["model"]),
            reply=str(result["reply"]),
        )
    except GeminiNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Gemini API request failed: {exc}",
        ) from exc


@app.post(
    "/api/investigate/message",
    response_model=InvestigationReport,
    tags=["Investigation"],
)
def investigate_message_endpoint(
    payload: MessageScanRequest,
) -> InvestigationReport:
    """Investigate a suspicious SMS, WhatsApp, email, or job offer using the AI agent."""
    try:
        return investigate_message(payload.text.strip())
    except GeminiNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Investigation failed: {exc}",
        ) from exc


@app.post(
    "/api/investigate/link",
    response_model=InvestigationReport,
    tags=["Investigation"],
)
def investigate_link_endpoint(
    payload: LinkScanRequest,
) -> InvestigationReport:
    """Safely investigate a suspicious URL without opening or visiting it."""
    try:
        return investigate_link(payload.url)
    except GeminiNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Link investigation failed: {exc}",
        ) from exc


@app.post(
    "/api/investigate/screenshot",
    response_model=InvestigationReport,
    tags=["Investigation"],
)
async def investigate_screenshot_endpoint(
    file: UploadFile = File(...),
) -> InvestigationReport:
    """Validate and investigate an uploaded screenshot using Gemini multimodal + tools."""
    image_bytes, mime_type = await validate_screenshot_upload(file)
    try:
        return investigate_screenshot(image_bytes, mime_type)
    except GeminiNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Screenshot investigation failed: {exc}",
        ) from exc
