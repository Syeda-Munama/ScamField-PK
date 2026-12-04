"""Unit tests for ScamField PK investigation tools and upload validation."""

import asyncio
import io
import unittest

from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers

from app.agent.tools import (
    analyze_pakistan_scam_patterns,
    extract_entities_from_text,
    inspect_domain_dns,
    inspect_url_safety,
)
from app.services.image_validation import (
    MAX_SCREENSHOT_BYTES,
    _detect_image_mime_from_bytes,
    validate_screenshot_upload,
)


class ToolTests(unittest.TestCase):
    def test_extract_entities_from_roman_urdu_scam(self) -> None:
        text = (
            "Apka BISP Rs. 25,000 manzoor hai. 0300-1234567 par OTP bhejen "
            "ya https://bit.ly/fake-bisp par click karen (8171)."
        )
        result = extract_entities_from_text(text)
        self.assertIn("0300-1234567", result["pk_mobile_numbers_found"])
        self.assertIn("8171", result["official_shortcodes_mentioned"])
        self.assertTrue(len(result["monetary_amounts_found"]) >= 1)
        self.assertIn("https://bit.ly/fake-bisp", result["urls_found"])

    def test_analyze_pakistan_scam_patterns_detects_bisp_and_otp(self) -> None:
        text = "Mubarak ho! Benazir Income Support manzoor, JazzCash OTP abhi bhejen warna block ho jayega."
        result = analyze_pakistan_scam_patterns(text)
        cats = result["matched_categories"]
        self.assertIn("government_or_welfare_impersonation", cats)
        self.assertIn("credential_or_otp_request", cats)
        self.assertIn("urgency_or_coercion", cats)
        self.assertTrue(result["has_roman_urdu_cues"])

    def test_analyze_pakistan_scam_patterns_benign_message(self) -> None:
        result = analyze_pakistan_scam_patterns(
            "Assalam o Alaikum, see you at the library at 3pm."
        )
        self.assertEqual(result["category_count"], 0)

    def test_inspect_url_safety_flags_lookalike_without_visiting(self) -> None:
        result = inspect_url_safety("http://hbl-verify-pk-secure.xyz/login")
        self.assertTrue(result["valid_url"])
        self.assertFalse(result["visited_url"])
        self.assertTrue(len(result["structural_signals"]) >= 3)
        self.assertTrue(len(result["impersonation_warnings"]) >= 1)

    def test_inspect_url_safety_recognizes_official_domain(self) -> None:
        result = inspect_url_safety("https://www.bisp.gov.pk")
        self.assertTrue(result["valid_url"])
        self.assertFalse(result["visited_url"])
        self.assertEqual(result["matches_known_official_pk_domain"], "bisp")
        self.assertEqual(result["impersonation_warnings"], [])

    def test_inspect_url_safety_rejects_non_http(self) -> None:
        result = inspect_url_safety("ftp://example.com/file")
        self.assertFalse(result["valid_url"])

    def test_inspect_domain_dns_handles_empty_hostname(self) -> None:
        result = inspect_domain_dns("   ")
        self.assertFalse(result["resolved"])


class ScreenshotValidationTests(unittest.TestCase):
    def _make_upload(
        self, filename: str, content: bytes, content_type: str
    ) -> UploadFile:
        return UploadFile(
            filename=filename,
            file=io.BytesIO(content),
            headers=Headers({"content-type": content_type}),
        )

    def test_detects_valid_magic_bytes(self) -> None:
        self.assertEqual(
            _detect_image_mime_from_bytes(b"\x89PNG\r\n\x1a\n1234"),
            "image/png",
        )
        self.assertEqual(
            _detect_image_mime_from_bytes(b"\xff\xd8\xff\xe01234"),
            "image/jpeg",
        )
        self.assertEqual(
            _detect_image_mime_from_bytes(b"RIFF\x00\x00\x00\x00WEBP"),
            "image/webp",
        )

    def test_rejects_disguised_text_as_png(self) -> None:
        upload = self._make_upload("fake.png", b"plain text", "image/png")
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(validate_screenshot_upload(upload))
        self.assertEqual(ctx.exception.status_code, 400)

    def test_rejects_unsupported_mime_type(self) -> None:
        upload = self._make_upload("doc.txt", b"hello", "text/plain")
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(validate_screenshot_upload(upload))
        self.assertEqual(ctx.exception.status_code, 415)

    def test_rejects_oversized_image(self) -> None:
        oversized = b"\x89PNG\r\n\x1a\n" + (b"0" * MAX_SCREENSHOT_BYTES)
        upload = self._make_upload("big.png", oversized, "image/png")
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(validate_screenshot_upload(upload))
        self.assertEqual(ctx.exception.status_code, 413)


if __name__ == "__main__":
    unittest.main()
