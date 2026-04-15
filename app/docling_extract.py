import logging
import tempfile
from pathlib import Path

from langchain_docling.loader import DoclingLoader, ExportType

logger = logging.getLogger(__name__)


def extract_markdown_with_docling(file_bytes: bytes, filename: str) -> str:
    """Extract document content as Markdown using Docling.

    Docling preserves document layout, tables, and structure — producing a
    Markdown representation that retains the logical relationships between
    elements (e.g., brand-column to product-row mappings in invoice tables).

    Args:
        file_bytes: Raw bytes of the source document.
        filename: Original filename (used to preserve extension for Docling).

    Returns:
        Markdown string representing the document's content and layout.
    """
    suffix = Path(filename).suffix or ".pdf"

    # Docling takes a file path, so we write bytes to a temp file
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        logger.info("  [docling] Loading document '%s' (%.1f KB) in MARKDOWN mode...",
                    filename, len(file_bytes) / 1024)

        loader = DoclingLoader(
            file_path=tmp_path,
            export_type=ExportType.MARKDOWN,
        )
        docs = loader.load()

        markdown_parts = [doc.page_content for doc in docs if doc.page_content]
        combined = "\n\n".join(markdown_parts)

        logger.info("  [docling] Produced %d document(s), total %d chars of Markdown",
                    len(docs), len(combined))
        return combined
    finally:
        try:
            Path(tmp_path).unlink()
        except OSError:
            pass
