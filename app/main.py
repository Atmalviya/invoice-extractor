import logging
import time
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.config import get_settings
from app.extractor import SUPPORTED_EXTS, extract_invoice
from app.models import InvoiceExtractionResult

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Invoice Line Item Extractor")


@app.get("/health")
def health():
    settings = get_settings()
    return {"status": "ok", "provider": settings.llm_provider, "model": settings.llm_model}


@app.post("/extract", response_model=InvoiceExtractionResult)
async def extract_endpoint(file: UploadFile = File(...)):
    logger.info("=== Received POST /extract — file: '%s' ===", file.filename)
    start = time.time()

    ext = Path(file.filename or "").suffix.lower()
    if ext not in SUPPORTED_EXTS:
        logger.warning("Rejected unsupported file type: %s", ext)
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {sorted(SUPPORTED_EXTS)}",
        )

    file_bytes = await file.read()
    if not file_bytes:
        logger.warning("Rejected empty file")
        raise HTTPException(status_code=400, detail="Empty file")

    logger.info("File read: %.1f KB", len(file_bytes) / 1024)

    result = extract_invoice(file_bytes, file.filename)

    logger.info("=== Request completed in %.2fs — returning %d line items ===", time.time() - start, len(result.lineItems))
    return result
