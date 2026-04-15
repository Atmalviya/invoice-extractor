"""LangExtract-based invoice extraction.

LangExtract (github.com/google/langextract) is a grounded-extraction library:
each extracted value is tied back to the exact span in the source document.
This gives us auditability — every field can be traced to where it came from
in the invoice text.

The library works via few-shot examples rather than a schema, so we define
prompt + example extractions for the entity classes we care about:
  - line_item (with attributes for title/sku/qty/price/etc.)
  - customer, merchant, summary (singleton fields)

After extraction we map the flat list of Extraction objects back into our
existing InvoiceExtractionResult Pydantic model so the API contract matches
/extract and /v2/extract.
"""
import logging
from typing import Any

import langextract as lx

from app.config import get_settings
from app.models import (
    Address,
    CustomerInfo,
    InvoiceExtractionResult,
    InvoiceSummary,
    LineItem,
    MerchantInfo,
)

logger = logging.getLogger(__name__)


PROMPT = """\
Extract structured invoice data from the provided text. Use exact text spans
from the source — do NOT paraphrase or invent values.

Emit these extraction classes:

1. line_item — one per purchased product/service row. Attributes:
   - title: short product name (no SKU). If the invoice has a usage/location
     column separate from the product description, use that as the title.
   - description: full product description text as shown on the invoice.
   - sku: part number / SKU code (short uppercase alphanumeric with hyphens
     like "AB-123", "SM-F968UZKAXAA"). null if absent.
   - quantity: numeric. Default 1 if not stated.
   - unit_price: numeric price per unit.
   - total: numeric line total.
   - room: section/room/area header this line sits under, normalized to the
     leaf segment only (strip breadcrumbs like "All Areas >"). null if the
     invoice has no sections.
   Do NOT emit line_item for: complimentary/free items, payment schedules,
   deposit breakdowns, subtotals, or summary rows.

2. customer — bill-to / ship-to party. Attributes: name, street_address, city,
   state, postal_code, country, email, phone.

3. merchant — the company issuing the invoice. Attributes: name,
   street_address, city, state, postal_code, country.

4. summary — invoice totals. Attributes: subtotal, discount, tax, grand_total,
   balance_due, purchase_date (MM/DD/YYYY).

Distinguish merchant from product brands — the merchant name should not be
prepended to product descriptions.

Carry a section header forward to all items beneath it until a new header
appears. Items from different sections stay separate even if identical.
"""


def _example_line_item(
    text: str,
    *,
    title: str,
    description: str,
    sku: str | None,
    quantity: str,
    unit_price: str,
    total: str,
    room: str | None,
) -> lx.data.Extraction:
    attrs: dict[str, Any] = {
        "title": title,
        "description": description,
        "sku": sku,
        "quantity": quantity,
        "unit_price": unit_price,
        "total": total,
        "room": room,
    }
    return lx.data.Extraction(
        extraction_class="line_item",
        extraction_text=text,
        attributes=attrs,
    )


EXAMPLES = [
    lx.data.ExampleData(
        text=(
            "ACME Supply Co.\n"
            "123 Market St, Springfield, IL 62701\n\n"
            "Bill To: Jane Doe — 42 Oak Ave, Shelbyville, IL 62565 — jane@example.com\n\n"
            "Kitchen\n"
            "1  Stainless Refrigerator  RF-2200-SS   1   $1,299.00   $1,299.00\n"
            "2  Dishwasher — quiet 44dB  DW-44Q       1   $  649.00   $  649.00\n\n"
            "Living Room\n"
            "3  LED TV 55\"  TV-55-LED   1   $  799.00   $  799.00\n\n"
            "Subtotal: $2,747.00\nTax: $164.82\nGrand Total: $2,911.82\n"
            "Date: 04/10/2026\n"
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="merchant",
                extraction_text="ACME Supply Co.",
                attributes={
                    "name": "ACME Supply Co.",
                    "street_address": "123 Market St",
                    "city": "Springfield",
                    "state": "IL",
                    "postal_code": "62701",
                    "country": None,
                },
            ),
            lx.data.Extraction(
                extraction_class="customer",
                extraction_text="Jane Doe — 42 Oak Ave, Shelbyville, IL 62565 — jane@example.com",
                attributes={
                    "name": "Jane Doe",
                    "street_address": "42 Oak Ave",
                    "city": "Shelbyville",
                    "state": "IL",
                    "postal_code": "62565",
                    "country": None,
                    "email": "jane@example.com",
                    "phone": None,
                },
            ),
            _example_line_item(
                "Stainless Refrigerator  RF-2200-SS   1   $1,299.00   $1,299.00",
                title="Stainless Refrigerator",
                description="Stainless Refrigerator",
                sku="RF-2200-SS",
                quantity="1",
                unit_price="1299.00",
                total="1299.00",
                room="Kitchen",
            ),
            _example_line_item(
                "Dishwasher — quiet 44dB  DW-44Q       1   $  649.00   $  649.00",
                title="Dishwasher",
                description="Dishwasher — quiet 44dB",
                sku="DW-44Q",
                quantity="1",
                unit_price="649.00",
                total="649.00",
                room="Kitchen",
            ),
            _example_line_item(
                'LED TV 55"  TV-55-LED   1   $  799.00   $  799.00',
                title='LED TV 55"',
                description='LED TV 55"',
                sku="TV-55-LED",
                quantity="1",
                unit_price="799.00",
                total="799.00",
                room="Living Room",
            ),
            lx.data.Extraction(
                extraction_class="summary",
                extraction_text="Subtotal: $2,747.00\nTax: $164.82\nGrand Total: $2,911.82\nDate: 04/10/2026",
                attributes={
                    "subtotal": "2747.00",
                    "discount": None,
                    "tax": "164.82",
                    "grand_total": "2911.82",
                    "balance_due": None,
                    "purchase_date": "04/10/2026",
                },
            ),
        ],
    ),
]


def _to_float(val: Any) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace("$", "").replace(",", "")
    if not s or s.lower() == "null":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _to_str(val: Any) -> str | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() == "null":
        return None
    return s


def _address_from_attrs(attrs: dict[str, Any]) -> Address | None:
    addr = Address(
        streetAddress=_to_str(attrs.get("street_address")),
        city=_to_str(attrs.get("city")),
        state=_to_str(attrs.get("state")),
        postalCode=_to_str(attrs.get("postal_code")),
        country=_to_str(attrs.get("country")),
    )
    if any([addr.streetAddress, addr.city, addr.state, addr.postalCode, addr.country]):
        return addr
    return None


def _line_item_from_extraction(ext: Any) -> LineItem:
    attrs = ext.attributes or {}
    qty = _to_float(attrs.get("quantity"))
    unit = _to_float(attrs.get("unit_price"))
    total = _to_float(attrs.get("total"))

    # Derive missing numeric fields when possible.
    if qty is None:
        qty = 1.0
    if unit is None and total is not None and qty:
        unit = total / qty
    if total is None and unit is not None and qty is not None:
        total = unit * qty

    return LineItem(
        title=_to_str(attrs.get("title")),
        description=_to_str(attrs.get("description")) or _to_str(ext.extraction_text),
        sku=_to_str(attrs.get("sku")),
        quantity=qty,
        unitPrice=unit,
        total=total,
        room=_to_str(attrs.get("room")),
    )


def _customer_from_extraction(ext: Any) -> CustomerInfo:
    attrs = ext.attributes or {}
    return CustomerInfo(
        name=_to_str(attrs.get("name")),
        address=_address_from_attrs(attrs),
        email=_to_str(attrs.get("email")),
        phone=_to_str(attrs.get("phone")),
    )


def _merchant_from_extraction(ext: Any) -> MerchantInfo:
    attrs = ext.attributes or {}
    return MerchantInfo(
        name=_to_str(attrs.get("name")),
        address=_address_from_attrs(attrs),
    )


def _summary_from_extraction(ext: Any) -> InvoiceSummary:
    attrs = ext.attributes or {}
    return InvoiceSummary(
        subtotal=_to_float(attrs.get("subtotal")),
        discount=_to_float(attrs.get("discount")),
        tax=_to_float(attrs.get("tax")),
        grandTotal=_to_float(attrs.get("grand_total")),
        balanceDue=_to_float(attrs.get("balance_due")),
        purchaseDate=_to_str(attrs.get("purchase_date")),
    )


def extract_with_langextract(text: str) -> InvoiceExtractionResult:
    """Run LangExtract on invoice text and return our Pydantic result.

    Uses the model configured via LANGEXTRACT_MODEL_ID (default gpt-4o-mini).
    """
    settings = get_settings()
    model_id = settings.langextract_model_id
    logger.info(
        "  [langextract] Invoking with model_id=%s, input=%d chars, examples=%d",
        model_id, len(text), len(EXAMPLES),
    )

    # Pick API key based on model family. LangExtract natively supports
    # OpenAI and Gemini; for OpenAI we pass the key explicitly so we don't
    # depend on LANGEXTRACT_API_KEY being set separately.
    kwargs: dict[str, Any] = {}
    if model_id.startswith(("gpt-", "o1", "o3", "o4")):
        if not settings.openai_api_key:
            raise RuntimeError(
                "LANGEXTRACT_MODEL_ID requests an OpenAI model but OPENAI_API_KEY is not set."
            )
        kwargs["api_key"] = settings.openai_api_key
        # OpenAI models don't support langextract's default schema constraint.
        kwargs["fence_output"] = True
        kwargs["use_schema_constraints"] = False

    annotated = lx.extract(
        text_or_documents=text,
        prompt_description=PROMPT,
        examples=EXAMPLES,
        model_id=model_id,
        **kwargs,
    )

    extractions = list(getattr(annotated, "extractions", []) or [])
    logger.info("  [langextract] Received %d extractions", len(extractions))

    line_items: list[LineItem] = []
    customer: CustomerInfo | None = None
    merchant: MerchantInfo | None = None
    summary: InvoiceSummary | None = None

    for ext in extractions:
        cls = getattr(ext, "extraction_class", None)
        if cls == "line_item":
            line_items.append(_line_item_from_extraction(ext))
        elif cls == "customer" and customer is None:
            customer = _customer_from_extraction(ext)
        elif cls == "merchant" and merchant is None:
            merchant = _merchant_from_extraction(ext)
        elif cls == "summary" and summary is None:
            summary = _summary_from_extraction(ext)
        else:
            logger.debug("  [langextract] Skipping extraction class=%s", cls)

    result = InvoiceExtractionResult(
        customer=customer,
        merchant=merchant,
        lineItems=line_items,
        summary=summary,
        extractionMethod="langextract",
    )
    logger.info(
        "  [langextract] Mapped to result — %d line items, customer=%s, merchant=%s",
        len(result.lineItems),
        result.customer.name if result.customer else None,
        result.merchant.name if result.merchant else None,
    )
    return result
