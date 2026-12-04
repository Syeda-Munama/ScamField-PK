"""In-memory validation for uploaded screenshot images (never persisted to disk)."""

from fastapi import HTTPException, UploadFile

MAX_SCREENSHOT_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_MIME_TYPES = {"image/png", "image/jpeg", "image/webp"}


def _detect_image_mime_from_bytes(data: bytes) -> str | None:
    """Detect PNG, JPEG, or WEBP strictly from file header magic bytes."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


async def validate_screenshot_upload(file: UploadFile) -> tuple[bytes, str]:
    """Read and validate an uploaded screenshot strictly in memory.

    Checks declared MIME type, maximum 5 MB size, non-empty content, and
    actual image magic bytes.
    """
    declared_type = (file.content_type or "").lower().strip()
    if declared_type not in ALLOWED_IMAGE_MIME_TYPES:
        raise HTTPException(
            status_code=415,
            detail=(
                "Unsupported file type. Only PNG, JPG/JPEG, and WEBP screenshots "
                "are accepted."
            ),
        )

    # Read 1 byte past the limit so oversized payloads are rejected cleanly
    raw_bytes = await file.read(MAX_SCREENSHOT_BYTES + 1)
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded screenshot is empty.")

    if len(raw_bytes) > MAX_SCREENSHOT_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Screenshot exceeds the 5 MB maximum allowed file size.",
        )

    detected_type = _detect_image_mime_from_bytes(raw_bytes)
    if detected_type is None or detected_type not in ALLOWED_IMAGE_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "File content does not match a valid PNG, JPEG, or WEBP image."
            ),
        )

    return raw_bytes, detected_type
