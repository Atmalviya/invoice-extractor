import logging
import time
from pathlib import Path

from app.config import get_settings
from app.llm_chain import extract_from_images, extract_from_text
from app.models import InvoiceExtractionResult
from app.text_extract import extract_text_from_pdf, is_text_sufficient
from app.vision_extract import pdf_pages_to_images

logger = logging.getLogger(__name__)

SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg"}
SUPPORTED_PDF_EXTS = {".pdf"}
SUPPORTED_EXTS = SUPPORTED_IMAGE_EXTS | SUPPORTED_PDF_EXTS


def extract_invoice(file_bytes: bytes, filename: str) -> InvoiceExtractionResult:
    """Extract invoice data from a PDF or image file.

    Strategy:
    - Images go straight to LLM vision.
    - PDFs: try text extraction first; if insufficient, fall back to vision.
    """
    total_start = time.time()
    ext = Path(filename).suffix.lower()
    settings = get_settings()
    logger.info("--- Starting extraction for '%s' (%.1f KB, ext=%s) ---", filename, len(file_bytes) / 1024, ext)

    if ext in SUPPORTED_IMAGE_EXTS:
        logger.info("[Step 1] Image file detected — sending directly to LLM vision")
        llm_start = time.time()
        result = extract_from_images([file_bytes])
        logger.info("[Step 2] LLM vision completed in %.2fs — %d line items extracted", time.time() - llm_start, len(result.lineItems))
        _log_result_summary(result, total_start)
        return result

    if ext in SUPPORTED_PDF_EXTS:
        # Step 1: try text extraction
        logger.info("[Step 1] Extracting text from PDF via pypdf...")
        text_start = time.time()
        text = extract_text_from_pdf(file_bytes)
        logger.info("[Step 1] Text extraction done in %.2fs — %d chars extracted", time.time() - text_start, len(text))

        if text:
            logger.info("[Step 1] Text preview (first 500 chars):\n%s", text[:500])

        sufficient = is_text_sufficient(text, threshold=settings.text_sufficiency_threshold)
        logger.info("[Step 2] Text sufficiency check: %s (threshold=%d chars)", "PASSED" if sufficient else "FAILED", settings.text_sufficiency_threshold)

        if sufficient:
            logger.info("[Step 3] Sending extracted text to LLM (provider=%s, model=%s)...", settings.llm_provider, settings.llm_model)
            llm_start = time.time()
            result = extract_from_text(text)
            logger.info("[Step 3] LLM text extraction completed in %.2fs — %d line items extracted", time.time() - llm_start, len(result.lineItems))
            _log_result_summary(result, total_start)
            return result

        # Step 3: fallback to vision
        logger.info("[Step 3] Text insufficient — falling back to vision mode")
        logger.info("[Step 3] Converting PDF pages to images (max_pages=%d)...", settings.max_vision_pages)
        img_start = time.time()
        images = pdf_pages_to_images(file_bytes, max_pages=settings.max_vision_pages)
        logger.info("[Step 3] Converted %d pages to images in %.2fs", len(images), time.time() - img_start)

        logger.info("[Step 4] Sending %d page images to LLM vision (provider=%s, model=%s)...", len(images), settings.llm_provider, settings.llm_model)
        llm_start = time.time()
        result = extract_from_images(images)
        logger.info("[Step 4] LLM vision extraction completed in %.2fs — %d line items extracted", time.time() - llm_start, len(result.lineItems))
        _log_result_summary(result, total_start)
        return result

    raise ValueError(f"Unsupported file type: {ext}. Supported: {SUPPORTED_EXTS}")


def _log_result_summary(result: InvoiceExtractionResult, total_start: float) -> None:
    """Log a summary of the extraction result."""
    elapsed = time.time() - total_start
    logger.info("--- Extraction complete in %.2fs ---", elapsed)
    logger.info("  Method:     %s", result.extractionMethod)
    logger.info("  Line items: %d", len(result.lineItems))

    if result.customer:
        logger.info("  Customer:   %s", result.customer.name or "(no name)")
    if result.merchant:
        logger.info("  Merchant:   %s", result.merchant.name or "(no name)")
    if result.summary:
        logger.info("  Grand total: %s", result.summary.grandTotal)

    rooms = set(item.room for item in result.lineItems if item.room)
    if rooms:
        logger.info("  Rooms:      %d — %s", len(rooms), ", ".join(sorted(rooms)))
