"""Deterministic investigation tools used by the ScamField PK Gemini agent.

Each function returns structured evidence dictionaries so the AI agent can
inspect messages, URLs, and extracted entities without guessing.
"""

import ipaddress
import re
import socket
from typing import Any
from urllib.parse import urlparse

import requests

from app.config import get_settings

_URL_REGEX = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'\)\]]+",
    re.IGNORECASE,
)
_BARE_SHORT_LINK_REGEX = re.compile(
    r"\b(?:bit\.ly|tinyurl\.com|t\.co|rb\.gy|cutt\.ly|is\.gd)/[^\s<>\"'\)\]]+",
    re.IGNORECASE,
)
_PK_PHONE_REGEX = re.compile(
    r"(?:\+92|0092|0)3\d{2}[-\s]?\d{7}\b"
)
_SHORTCODE_REGEX = re.compile(r"\b(?:8171|8558|3737|9966|8000|8300)\b")
_MONEY_REGEX = re.compile(
    r"(?:Rs\.?|PKR|AED|USD|SAR|\$)\s?[\d,]+(?:\.\d+)?|\b[\d,]+\s?(?:rupees|rs|pkr|aed|usd|sar)\b",
    re.IGNORECASE,
)

_URL_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "rb.gy",
    "cutt.ly",
    "is.gd",
    "goo.gl",
    "ow.ly",
}

_SUSPICIOUS_TLDS = {
    ".xyz",
    ".top",
    ".click",
    ".tk",
    ".ml",
    ".ga",
    ".cf",
    ".gq",
    ".club",
    ".vip",
    ".buzz",
    ".work",
}

_OFFICIAL_PK_DOMAINS: dict[str, set[str]] = {
    "bisp": {"bisp.gov.pk", "8171.bisp.gov.pk"},
    "nadra": {"nadra.gov.pk", "id.nadra.gov.pk"},
    "pta": {"pta.gov.pk", "dirbs.pta.gov.pk"},
    "fbr": {"fbr.gov.pk", "iris.fbr.gov.pk"},
    "hbl": {"hbl.com", "hbl.com.pk"},
    "ubl": {"ubldigital.com", "ubl.com.pk"},
    "meezan": {"meezanbank.com"},
    "mcb": {"mcb.com.pk"},
    "jazzcash": {"jazzcash.com.pk"},
    "easypaisa": {"easypaisa.com.pk"},
    "sadapay": {"sadapay.pk"},
    "nayapay": {"nayapay.com"},
}

_PATTERN_RULES: dict[str, list[str]] = {
    "credential_or_otp_request": [
        "otp",
        "mpin",
        "pin code",
        "atm pin",
        "cvv",
        "password",
        "passcode",
        "verification code",
        "biometric",
        "cnic",
        "شمار",
        "پن کوڈ",
        "او ٹی پی",
    ],
    "government_or_welfare_impersonation": [
        "bisp",
        "benazir income",
        "ehsaas",
        "8171",
        "imdadi raqam",
        "imdad",
        "nadra",
        "pta",
        "dirbs",
        "fbr",
        "بینظیر انکم",
        "احساس",
        "امداد",
    ],
    "wallet_or_bank_impersonation": [
        "jazzcash",
        "easypaisa",
        "sadapay",
        "nayapay",
        "hbl",
        "ubl",
        "meezan",
        "mcb",
        "allied bank",
        "account blocked",
        "account suspended",
        "temporarily restricted",
        "اکاؤنٹ بلاک",
        "ایزی پیسہ",
        "جاز کیش",
    ],
    "advance_fee_or_fake_job": [
        "processing fee",
        "registration fee",
        "visa fee",
        "security deposit",
        "advance payment",
        "free visa",
        "guaranteed job",
        "work from home",
        "limited slots",
        "confirm your seat",
        "رجسٹریشن فیس",
        "ویزا فیس",
    ],
    "prize_or_lottery_lure": [
        "mubarak ho",
        "manzoor",
        "jeeto pakistan",
        "inaam",
        "lottery",
        "lucky draw",
        "congratulations",
        "won a prize",
        "انعام",
        "مبارک ہو",
        "منظور",
    ],
    "urgency_or_coercion": [
        "abhi",
        "fauran",
        "aaj raat",
        "warna",
        "immediately",
        "urgent",
        "today only",
        "expire",
        "last warning",
        "block ho jayega",
        "band ho jayega",
        "فوری",
        "آج رات",
    ],
}


def extract_entities_from_text(text: str) -> dict[str, Any]:
    """Extract URLs, Pakistani phone numbers, short codes, and money amounts from text.

    Args:
        text: The message content submitted by the user.

    Returns:
        A dictionary listing extracted URLs, mobile numbers, short codes, and amounts.
    """
    urls = _URL_REGEX.findall(text)
    short_links = _BARE_SHORT_LINK_REGEX.findall(text)
    combined_urls = list(dict.fromkeys(urls + [f"https://{u}" for u in short_links]))

    phones = list(dict.fromkeys(_PK_PHONE_REGEX.findall(text)))
    shortcodes = list(dict.fromkeys(_SHORTCODE_REGEX.findall(text)))
    amounts = list(dict.fromkeys(_MONEY_REGEX.findall(text)))

    return {
        "urls_found": combined_urls,
        "pk_mobile_numbers_found": phones,
        "official_shortcodes_mentioned": shortcodes,
        "monetary_amounts_found": amounts,
        "character_count": len(text),
    }


def analyze_pakistan_scam_patterns(text: str) -> dict[str, Any]:
    """Scan English, Urdu, and Roman Urdu text for common Pakistan scam indicators.

    Args:
        text: The suspicious SMS, WhatsApp message, email, or job offer text.

    Returns:
        Matched scam categories, specific trigger phrases, and language cues.
    """
    lowered = text.lower()
    matched_categories: dict[str, list[str]] = {}

    for category, keywords in _PATTERN_RULES.items():
        hits = [kw for kw in keywords if kw in lowered]
        if hits:
            matched_categories[category] = hits

    has_urdu_script = bool(re.search(r"[\u0600-\u06FF]", text))
    roman_urdu_markers = ["apka", "aapka", "raqam", "bhejen", "warna", "karne", "manzoor", "mubarak", "abhi"]
    has_roman_urdu = any(marker in lowered for marker in roman_urdu_markers)

    return {
        "matched_categories": matched_categories,
        "category_count": len(matched_categories),
        "has_urdu_script": has_urdu_script,
        "has_roman_urdu_cues": has_roman_urdu,
        "note": (
            "Pattern matches are heuristic indicators and must be weighed "
            "with context — legitimate messages can occasionally contain brand names."
        ),
    }


_SUSPICIOUS_PATH_KEYWORDS = (
    "login",
    "verify",
    "verification",
    "otp",
    "mpin",
    "biometric",
    "kyc",
    "update-account",
    "suspend",
    "claim",
    "reward",
    "bisp",
)


def _host_matches_official_domain(host: str, official_domains: set[str]) -> bool:
    return any(host == d or host.endswith(f".{d}") for d in official_domains)


def _query_google_safe_browsing(url: str, api_key: str) -> dict[str, Any]:
    """Query Google Safe Browsing API v4 without visiting the target URL."""
    endpoint = (
        f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={api_key}"
    )
    payload = {
        "client": {"clientId": "scamfield-pk", "clientVersion": "0.5.0"},
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION",
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}],
        },
    }
    try:
        resp = requests.post(endpoint, json=payload, timeout=6)
        resp.raise_for_status()
        data = resp.json()
        matches = data.get("matches", [])
        if matches:
            threat_types = sorted(
                {m.get("threatType", "UNKNOWN_THREAT") for m in matches}
            )
            return {
                "safe_browsing_checked": True,
                "safe_browsing_status": "threat_detected",
                "safe_browsing_threats": threat_types,
                "safe_browsing_note": (
                    "Verified threat match returned by Google Safe Browsing API."
                ),
            }
        return {
            "safe_browsing_checked": True,
            "safe_browsing_status": "no_match_found",
            "safe_browsing_threats": [],
            "safe_browsing_note": (
                "No threat match found in Google Safe Browsing. "
                "Absence from the list does NOT prove a URL is safe."
            ),
        }
    except Exception as exc:
        return {
            "safe_browsing_checked": False,
            "safe_browsing_status": "lookup_error",
            "safe_browsing_threats": [],
            "safe_browsing_note": f"Google Safe Browsing lookup failed: {exc}",
        }


def inspect_url_safety(url: str) -> dict[str, Any]:
    """Safely inspect a URL's structure, brand impersonation, and Safe Browsing status without opening it.

    Args:
        url: The URL string to validate and inspect statically.

    Returns:
        Parsed host, structural warning signs, brand impersonation checks, and Safe Browsing status.
    """
    settings = get_settings()
    cleaned = url.strip()
    if cleaned.lower().startswith("www."):
        cleaned = f"https://{cleaned}"

    try:
        parsed = urlparse(cleaned)
    except ValueError as exc:
        return {"valid_url": False, "error": f"Failed to parse URL: {exc}"}

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return {
            "valid_url": False,
            "error": "URL must use http:// or https:// and include a valid hostname.",
        }

    host = (parsed.hostname or "").lower()
    path_and_query = f"{parsed.path}?{parsed.query}".lower()
    signals: list[str] = []

    if parsed.scheme == "http":
        signals.append("Uses unencrypted http:// instead of https://.")
    if "@" in parsed.netloc:
        signals.append(
            "Contains '@' userinfo syntax, often used to mask the real destination host."
        )
    if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host):
        signals.append("Uses a raw IPv4 address instead of a registered domain name.")
    if host in _URL_SHORTENERS:
        signals.append(
            f"Uses URL shortener '{host}', hiding the final destination."
        )
    if any(host.endswith(tld) for tld in _SUSPICIOUS_TLDS):
        signals.append("Uses a high-abuse low-cost top-level domain.")
    if host.count(".") >= 3:
        signals.append("Has unusually deep subdomain nesting.")
    if "xn--" in host:
        signals.append(
            "Contains Punycode ('xn--'), which can indicate an IDN lookalike domain."
        )
    if host.count("-") >= 2:
        signals.append("Hostname uses multiple hyphens, common in phishing lookalikes.")

    suspicious_path_hits = [
        kw for kw in _SUSPICIOUS_PATH_KEYWORDS if kw in path_and_query
    ]
    if suspicious_path_hits:
        signals.append(
            f"URL path/query contains sensitive action keywords: {', '.join(suspicious_path_hits)}."
        )

    impersonation_warnings: list[str] = []
    matched_official_brand: str | None = None
    for brand, official_domains in _OFFICIAL_PK_DOMAINS.items():
        if _host_matches_official_domain(host, official_domains):
            matched_official_brand = brand
        elif brand in host:
            impersonation_warnings.append(
                f"Hostname contains '{brand}' but is NOT an official domain ({', '.join(sorted(official_domains))})."
            )

    if settings.safe_browsing_configured:
        sb_result = _query_google_safe_browsing(cleaned, settings.safe_browsing_api_key)
    else:
        sb_result = {
            "safe_browsing_checked": False,
            "safe_browsing_status": "not_configured",
            "safe_browsing_threats": [],
            "safe_browsing_note": (
                "GOOGLE_SAFE_BROWSING_API_KEY is not configured; threat database lookup was not performed."
            ),
        }

    return {
        "valid_url": True,
        "visited_url": False,
        "normalized_url": cleaned,
        "scheme": parsed.scheme,
        "hostname": host,
        "path": parsed.path or "/",
        "matches_known_official_pk_domain": matched_official_brand,
        "structural_signals": signals,
        "impersonation_warnings": impersonation_warnings,
        **sb_result,
    }


def inspect_domain_dns(hostname: str) -> dict[str, Any]:
    """Perform a passive DNS lookup on a hostname without connecting to or opening the website.

    Args:
        hostname: The domain name (e.g. 'example.com') to resolve in DNS.

    Returns:
        Whether the hostname resolves in DNS and whether resolved IPs are public or reserved.
    """
    clean_host = hostname.strip().lower().split(":")[0]
    if not clean_host:
        return {"resolved": False, "error": "Empty hostname provided."}

    try:
        addr_info = socket.getaddrinfo(clean_host, None)
        ips = sorted({info[4][0] for info in addr_info if info[4]})
        reserved_ips = []
        for ip_str in ips:
            ip_obj = ipaddress.ip_address(ip_str)
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_reserved
                or ip_obj.is_link_local
            ):
                reserved_ips.append(ip_str)

        return {
            "hostname": clean_host,
            "visited_host": False,
            "resolved": True,
            "resolved_ip_count": len(ips),
            "contains_private_or_reserved_ip": bool(reserved_ips),
            "note": (
                "DNS resolution only confirms the domain points to an IP; "
                "it does not verify domain legitimacy or safety."
            ),
        }
    except socket.gaierror as exc:
        return {
            "hostname": clean_host,
            "visited_host": False,
            "resolved": False,
            "error": f"Domain did not resolve in DNS ({exc}).",
        }
