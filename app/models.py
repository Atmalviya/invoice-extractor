from typing import Optional

from pydantic import BaseModel, Field


class Address(BaseModel):
    streetAddress: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: Optional[str] = None


class CustomerInfo(BaseModel):
    name: Optional[str] = None
    address: Optional[Address] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class MerchantInfo(BaseModel):
    name: Optional[str] = None
    address: Optional[Address] = None


class LineItem(BaseModel):
    title: Optional[str] = Field(
        None,
        description="Short identifying label for this line item. If the invoice has a dedicated name or usage column, "
                    "use that. Otherwise use the product name. Should NOT include SKU."
    )
    description: Optional[str] = Field(
        None,
        description="Full description text as shown on the invoice, including product details, specs, or notes."
    )
    sku: Optional[str] = Field(
        None,
        description="Part number or SKU code if present; otherwise null."
    )
    quantity: Optional[float] = Field(None, description="Quantity purchased")
    unitPrice: Optional[float] = Field(None, description="Price per unit")
    total: Optional[float] = Field(None, description="Line item total amount")
    room: Optional[str] = Field(
        None,
        description="Room, area, or section where this item belongs, matching the section header "
                    "under which the line item appears. Null if the invoice has no sections."
    )


class InvoiceSummary(BaseModel):
    subtotal: Optional[float] = None
    discount: Optional[float] = None
    tax: Optional[float] = None
    grandTotal: Optional[float] = None
    balanceDue: Optional[float] = None
    purchaseDate: Optional[str] = Field(None, description="Date in MM/DD/YYYY format")


class InvoiceExtractionResult(BaseModel):
    customer: Optional[CustomerInfo] = None
    lineItems: list[LineItem] = Field(default_factory=list)
    summary: Optional[InvoiceSummary] = None
    merchant: Optional[MerchantInfo] = None
    extractionMethod: Optional[str] = Field(
        None, description="'text' or 'vision' — indicates which extraction path was used"
    )
