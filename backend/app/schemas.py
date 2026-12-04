"""Pydantic schemas for ScamField PK API requests and investigation reports."""

from typing import Literal, Optional
from urllib.parse import urlparse
from pydantic import BaseModel, Field, field_validator

ScannerMode = Literal["message", "link", "screenshot"]
RiskLevel = Literal["High Risk", "Suspicious", "Low Risk", "Unverified"]
EvidenceSeverity = Literal["high", "medium", "low", "info"]


class HealthResponse(BaseModel):
    """Health check response reporting service and integration status."""

    status: str
    service: str
    version: str
    gemini_configured: bool
    safe_browsing_configured: bool


class GeminiStatusResponse(BaseModel):
    """Configuration status for the Google Gemini integration."""

    gemini_configured: bool
    model: str
    message: str


class GeminiTestResponse(BaseModel):
    """Live diagnostic response from the Gemini API connection test."""

    connected: bool
    model: str
    reply: str


class EvidenceItem(BaseModel):
    """A single piece of evidence gathered by an investigation tool."""

    source: str
    finding: str
    severity: EvidenceSeverity = "info"


class MessageScanRequest(BaseModel):
    """Request payload for investigating a suspicious text message."""

    text: str = Field(
        min_length=5,
        max_length=5000,
        description="Suspicious SMS, WhatsApp message, email, or job offer text.",
    )


class LinkScanRequest(BaseModel):
    """Request payload for safely investigating a website URL."""

    url: str = Field(
        min_length=8,
        max_length=2048,
        description="Website URL starting with http:// or https://.",
    )

    @field_validator("url")
    @classmethod
    def validate_http_url(cls, value: str) -> str:
        cleaned = value.strip()
        parsed = urlparse(cleaned)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(
                "URL must start with http:// or https:// and include a valid domain."
            )
        return cleaned


class InvestigationReport(BaseModel):
    """Structured investigation report returned by the ScamField PK agent."""

    investigation_id: Optional[str] = None
    input_type: ScannerMode
    risk_level: RiskLevel
    risk_score: int = Field(
        ge=0,
        le=100,
        description="AI assessment score (0-100), not a verified probability.",
    )
    summary: str
    red_flags: list[str]
    evidence: list[EvidenceItem]
    tools_used: list[str] = Field(
        default_factory=list,
        description="Names of investigation tools invoked by the agent.",
    )
    explanation: str
    recommended_steps: list[str]
    uncertainty_notes: Optional[str] = None
    disclaimer: str = (
        "AI findings are decision support only, not a guarantee of safety. "
        "Never share passwords, OTPs, or banking credentials."
    )
    created_at: Optional[str] = None
