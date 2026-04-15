import logging

from langchain_core.messages import HumanMessage, SystemMessage

from app.config import get_settings
from app.models import InvoiceExtractionResult
from app.vision_extract import encode_image_base64

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an invoice data extraction specialist. Extract structured data from invoices \
regardless of their format, layout, or template.

Brand/Manufacturer Name Association:
Some invoices list brand or manufacturer names separately from product descriptions — \
for example in a sidebar, left column, or as standalone labels above each item row. \
When you detect this pattern, associate each brand name with its corresponding product \
and include it in the title and description. The brands typically appear in the same \
order as the products they correspond to within each section.

Important: distinguish between the merchant (the company issuing the invoice) and \
product brands (the manufacturers of individual items). The merchant name should NOT \
be prepended to product titles. Only include a brand in the title when it is the \
actual manufacturer of that specific product and is distinct from the merchant.

Room/Section Grouping:
If the invoice organizes items by room, area, category, or section, extract the \
section name for each item in the "room" field. Items from different sections must \
be listed separately even if they are identical products. Do not consolidate or \
deduplicate items across sections. If the invoice has no sections, set room to null.

What counts as a line item:
- Only extract items that represent actual purchased products or services.
- Do NOT include: complimentary offers, free trials, promotional giveaways, or \
  bonus items that are bundled automatically with another purchase at no cost. \
  These are perks of the main product, not independent line items.
- Do NOT include: payment schedules, deposit breakdowns, milestone payments, \
  financing installments, or summary/subtotal rows.

Rules:
- Extract ALL purchased line items from every section. Do not skip any section, \
  even if it has only one item.
- For each line item extract: title (short product name with brand if applicable), \
  description (full text as shown on the invoice), quantity, unitPrice, total, and room.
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
