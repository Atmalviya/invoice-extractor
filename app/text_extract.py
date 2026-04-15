import logging
from io import BytesIO

import pypdf

logger = logging.getLogger(__name__)

INVOICE_KEYWORDS = [
    "invoice", "total", "quantity", "amount", "price",
    "subtotal", "tax", "qty", "unit price", "date", "due",
    "bill to", "ship to", "order", "receipt",
]


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from all pages of a PDF using pypdf."""
    reader = pypdf.PdfReader(BytesIO(file_bytes))
    logger.info("  [pypdf] PDF has %d pages", len(reader.pages))
    pages_text = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        chars = len(text) if text else 0
        if text:
            pages_text.append(text)
        logger.info("  [pypdf] Page %d/%d: %d chars", i + 1, len(reader.pages), chars)
    combined = "\n\n".join(pages_text)
    logger.info("  [pypdf] Total extracted: %d chars from %d/%d pages with text", len(combined), len(pages_text), len(reader.pages))
    return combined


def is_text_sufficient(text: str, threshold: int = 100) -> bool:
    """Check if extracted text is sufficient for LLM text-based extraction.

    Sufficient means:
    1. Text length exceeds the character threshold.
    2. At least 2 invoice-related keywords are present.
    """
    stripped = text.strip()
    if len(stripped) < threshold:
        logger.info("  [sufficiency] FAILED — text too short (%d chars < %d threshold)", len(stripped), threshold)
        return False

    text_lower = stripped.lower()
    matched_keywords = [kw for kw in INVOICE_KEYWORDS if kw in text_lower]
    sufficient = len(matched_keywords) >= 2
    logger.info("  [sufficiency] %s — %d chars, %d/%d keywords matched: %s",
                "PASSED" if sufficient else "FAILED",
                len(stripped), len(matched_keywords), len(INVOICE_KEYWORDS),
                matched_keywords)
    return sufficient
