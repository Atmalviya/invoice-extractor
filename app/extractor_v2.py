import logging
import time
from pathlib import Path

from app.config import get_settings
from app.docling_extract import extract_markdown_with_docling
from app.extractor import SUPPORTED_IMAGE_EXTS, SUPPORTED_PDF_EXTS, SUPPORTED_EXTS
from app.llm_chain import extract_from_images, extract_from_text
from app.models import InvoiceExtractionResult
from app.text_extract import is_text_sufficient
from app.vision_extract import pdf_pages_to_images

logger = logging.getLogger(__name__)


def extract_invoice_v2(file_bytes: bytes, filename: str) -> InvoiceExtractionResult:
    """V2 extractor using Docling for layout-aware Markdown extraction.

    Strategy:
    - Images go straight to LLM vision (Docling is document-oriented).
    - PDFs: use Docling to produce layout-preserving Markdown, then hand to LLM.
      If Docling produces insufficient content, fall back to vision.
    """
    total_start = time.time()
    ext = Path(filename).suffix.lower()
    settings = get_settings()
    logger.info("--- [v2] Starting extraction for '%s' (%.1f KB, ext=%s) ---",
                filename, len(file_bytes) / 1024, ext)

    if ext in SUPPORTED_IMAGE_EXTS:
        logger.info("[v2 Step 1] Image file — sending directly to LLM vision")
        llm_start = time.time()
        result = extract_from_images([file_bytes])
        logger.info("[v2 Step 2] LLM vision completed in %.2fs — %d line items",
                    time.time() - llm_start, len(result.lineItems))
        _log_result_summary(result, total_start)
        return result

    if ext in SUPPORTED_PDF_EXTS:
        # Step 1: Docling Markdown extraction
        logger.info("[v2 Step 1] Extracting Markdown from PDF via Docling...")
        doc_start = time.time()
        try:
            markdown = extract_markdown_with_docling(file_bytes, filename)
            logger.info("[v2 Step 1] Docling extraction done in %.2fs — %d chars",
                        time.time() - doc_start, len(markdown))
        except Exception as e:
            logger.warning("[v2 Step 1] Docling extraction failed: %s — falling back to vision", e)
            markdown = ""

        if markdown:
            logger.info("[v2 Step 1] Markdown preview (first 500 chars):\n%s", markdown[:500])

        # Step 2: sufficiency check
        sufficient = is_text_sufficient(markdown, threshold=settings.text_sufficiency_threshold)
        logger.info("[v2 Step 2] Sufficiency check: %s",
                    "PASSED" if sufficient else "FAILED")

        if sufficient:
            logger.info("[v2 Step 3] Sending Markdown to LLM (provider=%s, model=%s)...",
                        settings.llm_provider, settings.llm_model)
            llm_start = time.time()
            result = extract_from_text(markdown)
            logger.info("[v2 Step 3] LLM extraction completed in %.2fs — %d line items",
                        time.time() - llm_start, len(result.lineItems))
            _log_result_summary(result, total_start)
            return result

        # Step 3: fallback to vision
        logger.info("[v2 Step 3] Docling output insufficient — falling back to vision")
        logger.info("[v2 Step 3] Converting PDF pages to images (max_pages=%d)...",
                    settings.max_vision_pages)
        img_start = time.time()
        images = pdf_pages_to_images(file_bytes, max_pages=settings.max_vision_pages)
        logger.info("[v2 Step 3] Converted %d pages in %.2fs",
                    len(images), time.time() - img_start)

        logger.info("[v2 Step 4] Sending %d images to LLM vision...", len(images))
        llm_start = time.time()
        result = extract_from_images(images)
        logger.info("[v2 Step 4] LLM vision completed in %.2fs — %d line items",
                    time.time() - llm_start, len(result.lineItems))
        _log_result_summary(result, total_start)
        return result

    raise ValueError(f"Unsupported file type: {ext}. Supported: {SUPPORTED_EXTS}")


def _log_result_summary(result: InvoiceExtractionResult, total_start: float) -> None:
    elapsed = time.time() - total_start
    logger.info("--- [v2] Extraction complete in %.2fs ---", elapsed)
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
