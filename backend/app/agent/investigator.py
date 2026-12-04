"""Core Gemini tool-calling investigation agent for ScamField PK."""

from datetime import datetime, timezone
from typing import Any, Callable, Optional
from uuid import uuid4

from google.genai import types
from pydantic import BaseModel, Field

from app.agent.tools import (
    analyze_pakistan_scam_patterns,
    extract_entities_from_text,
    inspect_domain_dns,
    inspect_url_safety,
)
from app.config import get_settings
from app.schemas import EvidenceItem, InvestigationReport, RiskLevel, ScannerMode
from app.services.gemini_client import generate_content_resilient, get_gemini_client

MAX_TOOL_TURNS = 5

TOOL_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "extract_entities_from_text": extract_entities_from_text,
    "analyze_pakistan_scam_patterns": analyze_pakistan_scam_patterns,
    "inspect_url_safety": inspect_url_safety,
    "inspect_domain_dns": inspect_domain_dns,
}

_SYSTEM_INSTRUCTION = """You are the ScamField PK AI Investigation Agent, a cybersecurity analyst protecting users in Pakistan.

Your job is to investigate suspicious messages, website URLs, and screenshots by ACTUALLY USING the provided tools before reaching conclusions.

Core rules:
1. For messages: call `extract_entities_from_text` and `analyze_pakistan_scam_patterns` first. If URLs are found, call `inspect_url_safety` (and `inspect_domain_dns` if helpful) for each URL.
2. For standalone links/URLs: always call `inspect_url_safety` AND `inspect_domain_dns` on the hostname.
   - Clearly distinguish a VERIFIED threat (e.g., Google Safe Browsing `threat_detected`) from an UNVERIFIED or unknown link (`no_match_found` or `not_configured`).
   - Absence from Safe Browsing does NOT mean a site is safe. If an unfamiliar domain has no threat match and no clear impersonation/structural red flags, label it "Unverified" (not "Low Risk" unless it matches a known official domain with HTTPS and zero warning signs).
   - Never claim to have visited or opened any URL.
3. Risk rules:
   - Never guarantee that anything is completely safe.
   - Allowed `risk_level` values: "High Risk", "Suspicious", "Low Risk", or "Unverified".
   - If evidence is insufficient or context is missing, label it "Unverified" and explain what cannot be verified.
   - Describe `risk_score` (0-100) as an AI assessment based on gathered signals, not a verified probability.
   - Remind users never to share passwords, OTPs, MPINs, or banking credentials.
"""


class _AgentReportDraft(BaseModel):
    """Structured output schema produced by Gemini after tool execution."""

    risk_level: RiskLevel
    risk_score: int = Field(ge=0, le=100)
    summary: str
    red_flags: list[str]
    evidence: list[EvidenceItem]
    explanation: str
    recommended_steps: list[str]
    uncertainty_notes: Optional[str] = None


def _execute_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Execute a registered investigation tool safely and return JSON-friendly output."""
    tool_fn = TOOL_REGISTRY.get(name)
    if tool_fn is None:
        return {"error": f"Unknown tool requested: {name}"}
    try:
        return tool_fn(**args)
    except Exception as exc:
        return {"error": f"Tool '{name}' failed: {exc}"}


def _run_agent_investigation(
    input_type: ScannerMode,
    initial_parts: list[types.Part],
    allowed_tools: list[Callable[..., dict[str, Any]]],
) -> InvestigationReport:
    """Shared Gemini function-calling + structured-report loop."""
    settings = get_settings()
    client = get_gemini_client()

    declarations = [
        types.FunctionDeclaration.from_callable(client=client, callable=fn)
        for fn in allowed_tools
    ]
    tool_config = types.Tool(function_declarations=declarations)

    contents: list[types.Content] = [
        types.Content(role="user", parts=initial_parts)
    ]
    tools_used: list[str] = []

    for _ in range(MAX_TOOL_TURNS):
        response = generate_content_resilient(
            client=client,
            primary_model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM_INSTRUCTION,
                tools=[tool_config],
                temperature=0.2,
            ),
        )

        if not response.candidates or not response.candidates[0].content:
            break

        model_content = response.candidates[0].content
        contents.append(model_content)

        if not response.function_calls:
            break

        response_parts: list[types.Part] = []
        for fc in response.function_calls:
            tool_name = fc.name or "unknown_tool"
            tool_args = dict(fc.args or {})
            result = _execute_tool(tool_name, tool_args)
            if tool_name not in tools_used:
                tools_used.append(tool_name)
            response_parts.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response=result,
                )
            )

        contents.append(types.Content(role="user", parts=response_parts))

    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=(
                        "Now produce the final structured investigation report JSON based ONLY "
                        "on the submitted input and the tool evidence above. "
                        "In each evidence item, set `source` to the actual tool or observation "
                        "source (for example: 'extract_entities_from_text', "
                        "'analyze_pakistan_scam_patterns', 'inspect_url_safety', "
                        "'inspect_domain_dns', or 'Google Safe Browsing API')."
                    )
                )
            ],
        )
    )

    final_response = generate_content_resilient(
        client=client,
        primary_model=settings.gemini_model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=_SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=_AgentReportDraft,
            temperature=0.1,
        ),
    )

    draft = _AgentReportDraft.model_validate_json(final_response.text or "{}")

    return InvestigationReport(
        investigation_id=str(uuid4()),
        input_type=input_type,
        risk_level=draft.risk_level,
        risk_score=draft.risk_score,
        summary=draft.summary,
        red_flags=draft.red_flags,
        evidence=draft.evidence,
        tools_used=tools_used,
        explanation=draft.explanation,
        recommended_steps=draft.recommended_steps,
        uncertainty_notes=draft.uncertainty_notes,
        created_at=datetime.now(timezone.utc).isoformat(),
    )


def investigate_message(text: str) -> InvestigationReport:
    """Run the Gemini tool-calling agent to investigate a suspicious text message."""
    return _run_agent_investigation(
        input_type="message",
        initial_parts=[
            types.Part.from_text(
                text=(
                    "Investigate the following submitted message for potential scam "
                    "activity in Pakistan. Use your tools to gather evidence first.\n\n"
                    f"--- SUBMITTED MESSAGE ---\n{text}\n--- END MESSAGE ---"
                )
            )
        ],
        allowed_tools=[
            extract_entities_from_text,
            analyze_pakistan_scam_patterns,
            inspect_url_safety,
            inspect_domain_dns,
        ],
    )


def investigate_link(url: str) -> InvestigationReport:
    """Run the Gemini tool-calling agent to investigate a suspicious URL safely."""
    return _run_agent_investigation(
        input_type="link",
        initial_parts=[
            types.Part.from_text(
                text=(
                    "Investigate the following submitted URL safely without visiting it. "
                    "Call `inspect_url_safety` and `inspect_domain_dns` first, then "
                    "clearly separate any verified threats from unverified/unknown status.\n\n"
                    f"--- SUBMITTED URL ---\n{url}\n--- END URL ---"
                )
            )
        ],
        allowed_tools=[inspect_url_safety, inspect_domain_dns],
    )


def investigate_screenshot(image_bytes: bytes, mime_type: str) -> InvestigationReport:
    """Run the Gemini multimodal + tool-calling agent on an uploaded screenshot."""
    return _run_agent_investigation(
        input_type="screenshot",
        initial_parts=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            types.Part.from_text(
                text=(
                    "Investigate this uploaded screenshot for potential scam activity in Pakistan.\n"
                    "1. Read and extract all visible text, sender info, phone numbers, "
                    "payment requests, and URLs shown in the image.\n"
                    "2. Pass the extracted visible text to `extract_entities_from_text` "
                    "and `analyze_pakistan_scam_patterns`.\n"
                    "3. If any URL appears in the screenshot, call `inspect_url_safety` "
                    "without visiting it.\n"
                    "4. Note any visual impersonation cues (fake logos, urgent banners, "
                    "suspicious payment screenshots) or image blur/unreadability.\n"
                    "If the image has no readable scam-related content or context is "
                    "insufficient, label it 'Unverified' and explain why."
                )
            ),
        ],
        allowed_tools=[
            extract_entities_from_text,
            analyze_pakistan_scam_patterns,
            inspect_url_safety,
            inspect_domain_dns,
        ],
    )
