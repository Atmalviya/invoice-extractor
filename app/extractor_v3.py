import logging
import time
from pathlib import Path

from app.config import get_settings
from app.extractor import SUPPORTED_EXTS, SUPPORTED_IMAGE_EXTS, SUPPORTED_PDF_EXTS
from app.langextract_extract import extract_with_langextract
from app.llm_chain import extract_from_images
from app.models import InvoiceExtractionResult
from app.text_extract import extract_text_from_pdf, is_text_sufficient
from app.vision_extract import pdf_pages_to_images

logger = logging.getLogger(__name__)


def extract_invoice_v3(file_bytes: bytes, filename: str) -> InvoiceExtractionResult:
    """V3 extractor using LangExtract for grounded, source-aware extraction.

    Strategy:
    - Images can't be handed to LangExtract (text-only), so they fall back to
      the existing LLM vision path.
    - PDFs: extract text via pypdf, then hand to LangExtract. If text is
      insufficient, fall back to vision (same behavior as v1/v2).
    """
    total_start = time.time()
    ext = Path(filename).suffix.lower()
    settings = get_settings()
    logger.info(
        "--- [v3] Starting extraction for '%s' (%.1f KB, ext=%s) ---",
        filename, len(file_bytes) / 1024, ext,
    )

    if ext in SUPPORTED_IMAGE_EXTS:
        logger.info("[v3 Step 1] Image file — LangExtract is text-only, using LLM vision")
        llm_start = time.time()
        result = extract_from_images([file_bytes])
        logger.info(
            "[v3 Step 2] LLM vision completed in %.2fs — %d line items",
            time.time() - llm_start, len(result.lineItems),
        )
        _log_result_summary(result, total_start)
        return result

    if ext in SUPPORTED_PDF_EXTS:
        # Step 1: text extraction via pypdf
        logger.info("[v3 Step 1] Extracting text from PDF via pypdf...")
        text_start = time.time()
        text = extract_text_from_pdf(file_bytes)
        logger.info(
            "[v3 Step 1] Text extraction done in %.2fs — %d chars",
            time.time() - text_start, len(text),
        )

        if text:
            logger.info("[v3 Step 1] Text preview (first 500 chars):\n%s", text[:500])

        sufficient = is_text_sufficient(text, threshold=settings.text_sufficiency_threshold)
        logger.info(
            "[v3 Step 2] Text sufficiency check: %s",
            "PASSED" if sufficient else "FAILED",
        )

        if sufficient:
            logger.info(
                "[v3 Step 3] Sending text to LangExtract (model_id=%s)...",
                settings.langextract_model_id,
            )
            lx_start = time.time()
            result = extract_with_langextract(text)
            logger.info(
                "[v3 Step 3] LangExtract completed in %.2fs — %d line items",
                time.time() - lx_start, len(result.lineItems),
            )
            _log_result_summary(result, total_start)
            return result

        # Step 3: fallback to vision
        logger.info("[v3 Step 3] Text insufficient — falling back to vision")
        logger.info(
            "[v3 Step 3] Converting PDF pages to images (max_pages=%d)...",
            settings.max_vision_pages,
        )
        img_start = time.time()
        images = pdf_pages_to_images(file_bytes, max_pages=settings.max_vision_pages)
        logger.info(
            "[v3 Step 3] Converted %d pages in %.2fs",
            len(images), time.time() - img_start,
        )

        logger.info("[v3 Step 4] Sending %d images to LLM vision...", len(images))
        llm_start = time.time()
        result = extract_from_images(images)
        logger.info(
            "[v3 Step 4] LLM vision completed in %.2fs — %d line items",
            time.time() - llm_start, len(result.lineItems),
        )
        _log_result_summary(result, total_start)
        return result

    raise ValueError(f"Unsupported file type: {ext}. Supported: {SUPPORTED_EXTS}")


def _log_result_summary(result: InvoiceExtractionResult, total_start: float) -> None:
    elapsed = time.time() - total_start
    logger.info("--- [v3] Extraction complete in %.2fs ---", elapsed)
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
