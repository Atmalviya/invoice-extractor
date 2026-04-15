import base64
from io import BytesIO

from pdf2image import convert_from_bytes


def pdf_pages_to_images(file_bytes: bytes, max_pages: int = 10) -> list[bytes]:
    """Convert PDF pages to PNG image bytes.

    Args:
        file_bytes: Raw PDF bytes.
        max_pages: Maximum number of pages to convert (controls cost).

    Returns:
        List of PNG image bytes, one per page.
    """
    images = convert_from_bytes(file_bytes, fmt="png", last_page=max_pages)
    result = []
    for img in images:
        buf = BytesIO()
        img.save(buf, format="PNG")
        result.append(buf.getvalue())
    return result


def encode_image_base64(image_bytes: bytes) -> str:
    """Base64-encode image bytes for LLM vision messages."""
    return base64.b64encode(image_bytes).decode("utf-8")
