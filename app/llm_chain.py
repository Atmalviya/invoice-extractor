import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.config import get_settings
from app.models import InvoiceExtractionResult
from app.vision_extract import encode_image_base64

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an invoice data extraction specialist. Extract structured data from invoices \
regardless of their format, layout, or template.

CRITICAL — Brand/Manufacturer Name Matching:
Many invoices and proposals use a two-column layout where brand/manufacturer names \
appear in a LEFT column or sidebar (e.g., "MartinLogan", "Audioquest", "Sonos", \
"Wattbox", "Control4") and the product descriptions appear in a RIGHT column or table. \
When extracted as text, the brand names often appear as standalone words on separate \
lines BEFORE or ABOVE their corresponding product descriptions.

You MUST match each brand name to its corresponding product description and PREPEND \
the brand name to both the title and description fields. For example:
- If you see "Audioquest" on one line and "Subwoofer 2.0M (Red/Black)" on the next, \
  the title should be "Audioquest Subwoofer 2.0M (Red/Black)".
- If you see "Sonos" on one line and "AMP" on the next, \
  the title should be "Sonos AMP".
- If you see "MartinLogan" on one line and "Triple 8\" Hybrid Subwoofer" below, \
  the title should be "MartinLogan Triple 8\" Hybrid Subwoofer".

The brand names and products are listed in the SAME ORDER — the first brand corresponds \
to the first product, the second brand to the second product, and so on within each \
room/section.

Room/Section Grouping:
Invoices and proposals often organize items by room or section (e.g., "Family Room", \
"Kitchen", "Theater Room"). Extract the room/section name for each item in the "room" field. \
Items from different rooms must be listed separately even if they are identical products. \
For example, if "Sonos AMP" appears in Kitchen, Gym, and Master Bath, output THREE \
separate line items, each with its respective room.

DO NOT consolidate or deduplicate items. If the same product appears in multiple rooms \
or multiple times in the same room, list each occurrence as a separate line item.

Rules:
- Extract ALL individual line items (products or services purchased) from EVERY \
  room/section. Do not skip any room, even if it has only one item.
- Do NOT include payment schedules, deposit breakdowns, milestone payments, \
  or summary subtotals as line items. Only include actual products/services.
- For each line item extract: title (brand + short product name), description \
  (brand + full text as shown on the invoice), quantity, unitPrice, total, and room.
- If quantity is not stated, default to 1.
- If unitPrice is missing but total and quantity are present, calculate \
  unitPrice = total / quantity.
- If total is missing but unitPrice and quantity are present, calculate \
  total = unitPrice * quantity.
- Extract customer info (name, address, email, phone) from "Bill To", \
  "Sold To", "Ship To", or similar sections.
- Extract merchant/vendor info (name, address) from the invoice header, \
  logo area, or "From" section.
- Extract summary totals: subtotal, discount, tax, grandTotal, balanceDue, \
  purchaseDate.
- Format dates as MM/DD/YYYY.
- Return null for any field you cannot confidently determine.
- For addresses, split into streetAddress, city, state, postalCode, country.\
"""


def get_llm():
    """Return a LangChain chat model based on the configured provider."""
    settings = get_settings()

    if settings.llm_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=settings.llm_model,
            api_key=settings.anthropic_api_key,
            temperature=0,
            max_tokens=16384,
        )
    else:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.openai_api_key,
            temperature=0,
            max_tokens=16384,
        )


def extract_from_text(text: str) -> InvoiceExtractionResult:
    """Extract invoice data from plain text using LLM structured output."""
    logger.info("  [LLM] Building text extraction chain (system prompt: %d chars, input text: %d chars)", len(SYSTEM_PROMPT), len(text))
    llm = get_llm().with_structured_output(InvoiceExtractionResult)
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Extract all invoice data from this text:\n\n{text}"),
    ]
    logger.info("  [LLM] Invoking LLM...")
    result = llm.invoke(messages)
    result.extractionMethod = "text"
    logger.info("  [LLM] Response received — %d line items, customer=%s, merchant=%s",
                len(result.lineItems),
                result.customer.name if result.customer else None,
                result.merchant.name if result.merchant else None)
    return result


def extract_from_images(image_bytes_list: list[bytes]) -> InvoiceExtractionResult:
    """Extract invoice data from page images using LLM vision + structured output."""
    total_size = sum(len(b) for b in image_bytes_list)
    logger.info("  [LLM] Building vision extraction chain (%d images, total %.1f MB)", len(image_bytes_list), total_size / (1024 * 1024))
    llm = get_llm().with_structured_output(InvoiceExtractionResult)

    content: list[dict] = [
        {"type": "text", "text": "Extract all invoice data from these invoice page images."}
    ]
    for i, img_bytes in enumerate(image_bytes_list):
        b64 = encode_image_base64(img_bytes)
        logger.info("  [LLM] Attached image %d/%d (%.1f KB)", i + 1, len(image_bytes_list), len(img_bytes) / 1024)
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{b64}"},
            }
        )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=content),
    ]
    logger.info("  [LLM] Invoking LLM vision...")
    result = llm.invoke(messages)
    result.extractionMethod = "vision"
    logger.info("  [LLM] Response received — %d line items, customer=%s, merchant=%s",
                len(result.lineItems),
                result.customer.name if result.customer else None,
                result.merchant.name if result.merchant else None)
    return result
