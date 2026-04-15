import re
import time
from datetime import datetime
from typing import Optional, Callable, Any

from app.core.config import config
from app.models.invoiceJobModel import InvoiceJobModel
from app.clients.invoiceOpenAIClient import InvoiceOpenAIClient
from app.services.invoice.invoiceExtractService import InvoiceExtractService


# Azure Document Intelligence field name mappings
# Maps conceptual field names to possible Azure DI field names (in priority order)
AZURE_DI_FIELD_MAPPINGS = {
    # Customer fields
    "customer_name": ["CustomerName", "CustomerAddressRecipient", "BillingAddressRecipient", "ShippingAddressRecipient"],
    "customer_address": ["CustomerAddress", "BillingAddress", "ShippingAddress"],

    # Vendor/Merchant fields
    "vendor_name": ["VendorName", "VendorAddressRecipient"],
    "vendor_address": ["VendorAddress"],

    # Invoice identification
    "invoice_id": ["InvoiceId", "InvoiceNumber"],
    "purchase_order": ["PurchaseOrder", "PurchaseOrderNumber", "PONumber"],

    # Dates
    "invoice_date": ["InvoiceDate", "Date", "PurchaseDate"],
    "due_date": ["DueDate", "PaymentDueDate"],

    # Financial totals
    "subtotal": ["SubTotal", "Subtotal"],
    "tax": ["TotalTax", "Tax", "TaxAmount"],
    "invoice_total": ["InvoiceTotal", "Total", "GrandTotal"],
    "amount_due": ["AmountDue", "BalanceDue", "TotalDue"],
    "discount": ["TotalDiscount", "Discount"],

    # Payment
    "payment_term": ["PaymentTerm", "PaymentTerms", "Terms"],

    # Line items
    "items": ["Items", "LineItems"],
}

# Line item field mappings
AZURE_DI_LINE_ITEM_MAPPINGS = {
    "description": ["Description", "ProductName", "ItemDescription"],
    "quantity": ["Quantity", "Qty"],
    "unit_price": ["UnitPrice", "Price", "Rate"],
    "amount": ["Amount", "Total", "LineTotal"],
    "product_code": ["ProductCode", "SKU", "ItemCode"],
    "unit": ["Unit", "UnitOfMeasure"],
}


def getField(fields: dict, fieldKey: str, mappings: dict = AZURE_DI_FIELD_MAPPINGS) -> Any:
    """
    Resolve a field value from Azure DI fields using the mapping configuration.
    Returns the first non-None value found, or None if no match.
    """
    possibleNames = mappings.get(fieldKey, [])
    for name in possibleNames:
        value = fields.get(name)
        if value is not None:
            return value
    return None


def getLineItemField(item: dict, fieldKey: str) -> Any:
    """
    Get a line item field value using the line item mapping configuration.
    Returns the first non-None value found, or None if no match.
    """
    return getField(item, fieldKey, AZURE_DI_LINE_ITEM_MAPPINGS)


def getEmailFromText(text: str) -> Optional[str]:
    """Extract the first email address from text."""
    if not text:
        return None
    emailPattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(emailPattern, text)
    return match.group(0) if match else None


def getPhoneFromText(text: str) -> Optional[str]:
    """Extract the first phone number from text."""
    if not text:
        return None
    # Matches various phone formats: (123) 456-7890, 123-456-7890, 123.456.7890, +1 123 456 7890, etc.
    phonePattern = r'(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    match = re.search(phonePattern, text)
    return match.group(0) if match else None


def getCustomerContactFromRawContent(rawContent: str, customerName: Optional[str], customerAddress: Optional[str]) -> dict:
    """
    Extract customer email and phone from raw content based on proximity to customer name/address.
    Searches within a window of lines near where customer info appears.
    """
    result = {"email": None, "phone": None}

    if not rawContent:
        return result

    lines = rawContent.split('\n')
    searchText = None

    # Strategy 1: Find customer name in raw content and search nearby lines
    if customerName:
        customerNameLower = customerName.lower()
        for i, line in enumerate(lines):
            if customerNameLower in line.lower():
                # Search within 8 lines after customer name (covers address block + contact info)
                startIdx = i
                endIdx = min(i + 8, len(lines))
                searchText = '\n'.join(lines[startIdx:endIdx])
                break

    # Strategy 2: If customer name not found, try customer address parts
    if not searchText and customerAddress:
        # Use first significant part of address (street or city)
        addressParts = [p.strip() for p in customerAddress.replace(',', '\n').split('\n') if p.strip()]
        for part in addressParts[:2]:  # Check first 2 parts
            partLower = part.lower()
            for i, line in enumerate(lines):
                if partLower in line.lower():
                    startIdx = max(0, i - 2)  # Include 2 lines before (might have email above address)
                    endIdx = min(i + 6, len(lines))
                    searchText = '\n'.join(lines[startIdx:endIdx])
                    break
            if searchText:
                break

    # Strategy 3: Look for "Bill To" / "Ship To" / "Customer" section headers
    if not searchText:
        sectionKeywords = ["bill to", "sold to", "ship to", "customer:", "client:"]
        for i, line in enumerate(lines):
            lineLower = line.lower()
            if any(kw in lineLower for kw in sectionKeywords):
                startIdx = i
                endIdx = min(i + 10, len(lines))
                searchText = '\n'.join(lines[startIdx:endIdx])
                break

    if searchText:
        result["email"] = getEmailFromText(searchText)
        result["phone"] = getPhoneFromText(searchText)

    return result


class JobRepository:
    """Job repository for invoice processing."""
    
    def __init__(self):
        """Initialize the JobRepository."""
        self.jobModel = InvoiceJobModel()
    
    def initJob(self, jobId: str, objectKey: str, warningList: Optional[list[str]] = None) -> None:
        """Initialize a new job in dynamodb"""
        self.jobModel.initJob(jobId, objectKey, warningList)

    def updateJob(self, jobId: str, **fields) -> None:
        """Update the job in dynamodb."""
        self.jobModel.updateJob(jobId, **fields)

    def incrementRetry(self, jobId: str, keyName: str) -> int:
        """Increment the retry count for the job."""
        return self.jobModel.incrementRetry(jobId, keyName)

class RetryExecutor:
    """Retry executor for invoice processing."""
    
    def __init__(self, repo: JobRepository):
        """Initialize the RetryExecutor."""
        self._repo = repo

    def run(self, func: Callable[[], Any], jobId: str, retryKey: str, maxAttempts: int, baseDelay: float = 1.0) -> Any:
        """Run the function with retry."""
        attemptCount = 0
        while True:
            try:
                return func()
            except Exception as e:
                attemptCount = self._repo.incrementRetry(jobId, retryKey)
                if attemptCount >= maxAttempts:
                    raise e
                sleepSeconds = min(60.0, baseDelay * (2 ** (attemptCount - 1)))
                time.sleep(sleepSeconds)

class InvoiceProcessor:
    def __init__(self, repo: JobRepository, retry: RetryExecutor):
        """Initialize the InvoiceProcessor."""
        self._repo = repo
        self._retry = retry
        self.extractService = InvoiceExtractService()
        self.openAiClient = InvoiceOpenAIClient()

    def _getTransformedResponse(self, invoiceJson: dict, rawContent: Optional[str] = None) -> dict:
        """
        Map the Azure DI invoice JSON output to the desired UploadResponse.result schema.
        Expected invoiceJson shape: {"doc_type": "...", "fields": {...}}.
        Uses AZURE_DI_FIELD_MAPPINGS to handle varying field names from Azure DI.

        Args:
            invoiceJson: The Azure DI invoice JSON output
            rawContent: Raw text content from the document for extracting email/phone
        """
        fields = invoiceJson.get("fields", {}) if isinstance(invoiceJson, dict) else {}

        def getFormattedAddressAsString(addr: dict) -> Optional[str]:
            """Get formatted address dict as a single string (for backward compatibility or display)."""
            if not isinstance(addr, dict):
                return None
            parts = []
            street = addr.get("street_address")
            unit = addr.get("unit")
            city = addr.get("city")
            state = addr.get("state")
            country = addr.get("country_region")
            postal = addr.get("postal_code")

            if street:
                parts.append(street)
            if unit:
                parts.append(unit)
            cityState = ", ".join([c for c in [city, state] if c])
            if cityState:
                parts.append(cityState)
            if country:
                parts.append(country)
            if postal:
                parts.append(postal)

            return ", ".join(parts) if parts else None

        def getFormattedAddressAsObject(addr: dict) -> dict:
            """Get formatted address dict as structured object with separate fields."""
            if not isinstance(addr, dict):
                return {
                    "streetAddress": None,
                    "city": None,
                    "state": None,
                    "postalCode": None,
                    "country": None
                }

            # Combine street_address with unit if present
            streetAddress = addr.get("street_address")
            unit = addr.get("unit")
            if streetAddress and unit:
                streetAddress = f"{streetAddress}, {unit}"
            elif unit:
                streetAddress = unit

            return {
                "streetAddress": streetAddress,
                "city": addr.get("city"),
                "state": addr.get("state"),
                "postalCode": addr.get("postal_code"),
                "country": addr.get("country_region")
            }

        def cleanDescriptionText(s: Optional[str]) -> Optional[str]:
            if not s or not isinstance(s, str):
                return None
            return " ".join(s.replace("\n", " ").split())

        def getTitleFromDescription(desc: Optional[str]) -> Optional[str]:
            if not desc or not isinstance(desc, str):
                return None
            firstLine = desc.split("\n", 1)[0].strip()
            return firstLine or None

        def getCurrencyAmount(field: Any) -> Optional[float]:
            """Extract amount from currency field (handles dict with 'amount' key)."""
            if isinstance(field, dict):
                return field.get("amount")
            return None

        def formatPurchaseDate(dateValue: Any) -> Optional[str]:
            """Format date as MM/DD/YYYY if possible; otherwise return original or None."""
            if isinstance(dateValue, str):
                try:
                    parsed = datetime.fromisoformat(dateValue)
                    return parsed.strftime("%m/%d/%Y")
                except Exception:
                    return dateValue
            if hasattr(dateValue, "isoformat"):
                try:
                    parsed = datetime.fromisoformat(dateValue.isoformat())
                    return parsed.strftime("%m/%d/%Y")
                except Exception:
                    return str(dateValue)
            return None

        # Get fields using mappings
        vendorName = getField(fields, "vendor_name")
        vendorAddressDetails = getField(fields, "vendor_address") or {}
        customerName = getField(fields, "customer_name")
        customerAddressDetails = getField(fields, "customer_address") or {}

        # Summary fields
        subtotal = getField(fields, "subtotal")
        tax = getField(fields, "tax")
        invoiceTotal = getField(fields, "invoice_total")
        amountDue = getField(fields, "amount_due")
        discount = getField(fields, "discount")
        purchaseDateRaw = getField(fields, "invoice_date")

        # Map line items
        items = []
        lineItemsRaw = getField(fields, "items") or []
        for item in lineItemsRaw:
            if not isinstance(item, dict):
                continue

            desc = getLineItemField(item, "description")
            qty = getLineItemField(item, "quantity")
            amt = getLineItemField(item, "amount")
            unitPriceRaw = getLineItemField(item, "unit_price")

            total = getCurrencyAmount(amt)
            unitPrice = getCurrencyAmount(unitPriceRaw)

            # Calculate unit price from total/quantity if not provided
            if unitPrice is None and total is not None and isinstance(qty, (int, float)) and qty:
                try:
                    unitPrice = total / qty
                except Exception:
                    unitPrice = None

            items.append({
                "title": getTitleFromDescription(desc) or vendorName or None,
                "description": cleanDescriptionText(desc),
                "quantity": qty,
                "unitPrice": unitPrice,
                "total": total
            })

        # Get customer email/phone from raw content using proximity to customer name/address
        customerContact = getCustomerContactFromRawContent(
            rawContent,
            customerName,
            getFormattedAddressAsString(customerAddressDetails)
        )

        output = {
            "customer": {
                "name": customerName,
                "address": getFormattedAddressAsObject(customerAddressDetails),
                "email": customerContact.get("email"),
                "phone": customerContact.get("phone")
            },
            "lineItems": items,
            "summary": {
                "subtotal": getCurrencyAmount(subtotal),
                "discount": getCurrencyAmount(discount),
                "tax": getCurrencyAmount(tax),
                "grandTotal": getCurrencyAmount(invoiceTotal),
                "balanceDue": getCurrencyAmount(amountDue),
                "purchaseDate": formatPurchaseDate(purchaseDateRaw)
            },
            "merchant": {
                "name": vendorName,
                "address": getFormattedAddressAsObject(vendorAddressDetails)
            }
        }
        return output

    def process(self, jobId: str, filePath: str, fileExt: str, warningList: list[str]) -> dict:
        """Process an invoice file through the complete pipeline and return the result."""
        try:
            totalStartTime = time.perf_counter()
            self._repo.updateJob(jobId, state="FILE_CHECKED")

          
            extractionResult = self._extractDocumentContent(jobId, filePath, fileExt)
           

            if not extractionResult:
                self._repo.updateJob(jobId, error="no_text_extracted", result="FAILED")
                raise Exception("no_text_extracted")

            self._repo.updateJob(jobId, state="EXTRACTED")

            invoiceJsonDocument = None
            llmInputText = ""
            rawContent = None

            if isinstance(extractionResult, dict) and "resultType" in extractionResult:
                if extractionResult.get("resultType") == "azureDocIntelligenceInvoiceJson":
                    invoiceJsonDocument = extractionResult.get("invoiceJson")
                    # Extract raw content from Azure analysis result for email/phone extraction
                    azureAnalysisResult = extractionResult.get("azureAnalysisResult")
                    if azureAnalysisResult and hasattr(azureAnalysisResult, 'content'):
                        rawContent = azureAnalysisResult.content
                elif extractionResult.get("resultType") == "text":
                    textExtractionResult = extractionResult.get("textExtractionResult") or {}
                    if isinstance(textExtractionResult, dict):
                        llmInputText = textExtractionResult.get("extracted_text")  or ""


            if isinstance(invoiceJsonDocument, dict) and invoiceJsonDocument.get("fields"):
                mapped = self._getTransformedResponse(invoiceJsonDocument, rawContent)

                if self._isAzureDIResultSufficient(mapped, rawContent):
                    result = self._cleanAddresses(mapped)
                    self._repo.updateJob(jobId, state="COMPLETED", result=result)
                    return result

                # Quality gate failed — get pypdf text for LLM fallback
                print("⚠️ Azure DI quality gate failed — falling through to LLM")
                if not llmInputText and fileExt == ".pdf":
                    try:
                        llmInputText = self.extractService._extractPdfTextDirect(filePath)
                    except Exception:
                        llmInputText = rawContent or ""

                # Hybrid: use Azure DI partial data + LLM for line items
                result = self._processWithHybridLlm(jobId, llmInputText, mapped)
                result = self._cleanAddresses(result)
                self._repo.updateJob(jobId, state="COMPLETED", result=result)
                return result

            llmStartTime = time.perf_counter()
            result = self._processWithLlm(jobId, llmInputText)
            result = self._cleanAddresses(result)

            self._repo.updateJob(jobId, state="COMPLETED", result=result)
            return result
        except Exception as e:
            self._repo.updateJob(jobId, error=str(e), result="FAILED")
            raise Exception(str(e))

    def _isAzureDIResultSufficient(self, mapped: dict, rawContent: Optional[str] = None) -> bool:
        """
        Check whether Azure DI's structured extraction is trustworthy.
        Returns False if items look like payment schedules, summary breakdowns,
        or if too few items were extracted relative to document size.
        """
        items = mapped.get("lineItems", [])

        # Check 1: No items at all
        if len(items) == 0:
            return False

        # Check 2: Payment schedule detection
        PAYMENT_KEYWORDS = [
            "deposit", "progress billed", "rough in", "trim out",
            "finish out", "milestone", "retainer", "final payment",
            "upon completion", "material deposit"
        ]
        paymentCount = sum(
            1 for item in items
            if any(kw in (item.get("description") or "").lower() for kw in PAYMENT_KEYWORDS)
        )
        if paymentCount > len(items) * 0.5:
            print(f"   ⚠️ Quality gate: {paymentCount}/{len(items)} items look like payment schedule entries")
            return False

        # Check 3: Summary-line detection (items that are actually summary breakdowns)
        SUMMARY_KEYWORDS = [
            "product + labor", "product + installation", "product + equipment",
            "equipment total", "project subtotal", "white glove", "project delivery",
            "labor discount", "materials - retro", "project management"
        ]
        summaryCount = sum(
            1 for item in items
            if any(kw in (item.get("description") or "").lower() for kw in SUMMARY_KEYWORDS)
            and item.get("quantity") in (None, 1)
        )
        if summaryCount > len(items) * 0.5:
            print(f"   ⚠️ Quality gate: {summaryCount}/{len(items)} items look like summary breakdowns")
            return False

        # Check 4: Multi-page document but very few items
        if rawContent:
            pageBreaks = rawContent.count('\f') + 1
            if pageBreaks >= 4 and len(items) <= 2:
                print(f"   ⚠️ Quality gate: {pageBreaks} pages but only {len(items)} items — likely missed sections")
                return False

        return True

    def _processWithHybridLlm(self, jobId: str, llmInputText: str, azureDIPartial: dict) -> dict:
        """
        Use LLM for line items but keep Azure DI's customer/merchant/summary if they look good.
        This merges the best of both: Azure DI for structured fields, LLM for line item extraction.
        """
        llmResult = self._processWithLlm(jobId, llmInputText)
        merged = llmResult.copy()

        # Prefer Azure DI customer if it has a name
        azureCustomer = azureDIPartial.get("customer", {})
        if azureCustomer.get("name"):
            # Merge: keep Azure DI customer but supplement with LLM email/phone if Azure missed them
            llmCustomer = llmResult.get("customer", {})
            if not azureCustomer.get("email") and llmCustomer.get("email"):
                azureCustomer["email"] = llmCustomer["email"]
            if not azureCustomer.get("phone") and llmCustomer.get("phone"):
                azureCustomer["phone"] = llmCustomer["phone"]
            merged["customer"] = azureCustomer

        # Prefer Azure DI merchant if it has a name
        azureMerchant = azureDIPartial.get("merchant", {})
        if azureMerchant.get("name"):
            merged["merchant"] = azureMerchant

        # For summary, pick whichever has more non-null fields
        azureSummary = azureDIPartial.get("summary", {})
        llmSummary = llmResult.get("summary", {})
        azureNonNull = sum(1 for v in azureSummary.values() if v is not None)
        llmNonNull = sum(1 for v in llmSummary.values() if v is not None)
        if azureNonNull > llmNonNull:
            merged["summary"] = azureSummary

        print(f"   ✅ Hybrid merge: {len(merged.get('lineItems', []))} LLM items, Azure DI customer/merchant/summary")
        return merged

    def _extractDocumentContent(self, jobId: str, filePath: str, fileExt: str) -> str:
        """Extract content from PDF documents and images."""
        if fileExt == ".pdf":
            return self._extractPdfContent(jobId, filePath)
        elif fileExt in [".png", ".jpg", ".jpeg"]:
            return self._extractImageContent(jobId, filePath)
        else:
            self._repo.updateJob(jobId, error="unsupported_type", result="FAILED")
            return ""

    def _extractImageContent(self, jobId: str, filePath: str) -> str:
        """Extract content from image using Azure Document Intelligence."""
        
        # Check if Document Intelligence is available
        if not self.extractService.isDocumentIntelligenceAvailable():
            self._repo.updateJob(jobId, error="document_intelligence_not_configured", result="FAILED")
            raise Exception("Azure Document Intelligence is required for image processing. Please configure it.")
        
        # Use Document Intelligence for image processing
        def docIntelligenceImageCall():
            return self.extractService.extractImageWithDocumentIntelligence(filePath)
        
        extraction = self._retry.run(docIntelligenceImageCall, jobId, "document_intelligence_image", 
                              config["invoices"]["OCR_MAX_RETRIES"], baseDelay=2.0)

        # Normalize image extraction output to match PDF envelope expectations
        if isinstance(extraction, dict) and extraction.get("resultType"):
            return extraction  # already in envelope shape

        if isinstance(extraction, dict) and extraction.get("fields"):
            return {
                "resultType": "azureDocIntelligenceInvoiceJson",
                "invoiceJson": extraction,
                "azureAnalysisResult": None
            }

        return {
            "resultType": "text",
            "textExtractionResult": extraction if isinstance(extraction, dict) else {"extracted_text": extraction},
            "azureAnalysisResult": None
        }

    def _extractPdfContent(self, jobId: str, filePath: str) -> str:
        """
        PDF extraction strategy:
        - Step 1: Try Azure DI invoice model -> invoiceJson (preferred)
        - Step 2: If invoiceJson not available, prefer pypdf text extraction (fast) when possible
        - Step 3: Otherwise fall back to Azure DI text (OCR/content) and later LLM in processor
        """

        def docIntelligenceCall():
            return self.extractService.extractPdfWithDocumentIntelligence(filePath)

        docIntelligenceResult = None
        if self.extractService.isDocumentIntelligenceAvailable():
            docIntelligenceResult = self._retry.run(
                docIntelligenceCall,
                jobId,
                "document_intelligence",
                config["invoices"]["OCR_MAX_RETRIES"],
                baseDelay=2.0
            )

        # Case A: Azure DI produced invoiceJson
        if isinstance(docIntelligenceResult, dict) and docIntelligenceResult.get("resultType") == "azureDocIntelligenceInvoiceJson":
            return docIntelligenceResult

        # Case B: invoiceJson missing -> try pypdf text extraction first (fast for text PDFs)
        try:
            isTextExtractable = bool(self.extractService.isPdfTextExtractable(filePath))
        except Exception:
            isTextExtractable = False

        if isTextExtractable:
            def pypdfTextExtractionCall():
                return self.extractService._extractPdfTextDirect(filePath)

            extractedText = self._retry.run(
                pypdfTextExtractionCall,
                jobId,
                "text_extraction",
                config["invoices"]["OCR_MAX_RETRIES"],
                baseDelay=1.0
            )
            return {
                "resultType": "text",
                "textExtractionResult": {"extracted_text": extractedText or ""},
                "azureAnalysisResult": docIntelligenceResult.get("azureAnalysisResult") if isinstance(docIntelligenceResult, dict) else None
            }

        # Image-based PDFs: fall back to Azure DI text if available; otherwise fail.
        if isinstance(docIntelligenceResult, dict) and docIntelligenceResult.get("resultType") == "text":
            return docIntelligenceResult

        self._repo.updateJob(jobId, error="document_intelligence_not_configured", result="FAILED")
        raise Exception("Azure Document Intelligence is required for image-based PDF processing. Please configure it.")

    def _processWithLlm(self, jobId: str, markDownOutput: str) -> dict:
        """Process extracted content with LLM."""
        def llmCall():
            return self.openAiClient.extractInvoiceData(markDownOutput)
        
        result = self._retry.run(llmCall, jobId, "llm", config["invoices"]["LLM_MAX_RETRIES"], baseDelay=2.0)
        return result

    def _cleanAddresses(self, result: dict) -> dict:
        """Clean up addresses and text fields - replace newlines with spaces/commas"""

        def getCleanedAddressObject(addr: dict) -> dict:
            """Clean newlines from address object fields."""
            if not isinstance(addr, dict):
                return addr
            for key in ["streetAddress", "city", "state", "postalCode", "country"]:
                if key in addr and isinstance(addr[key], str):
                    addr[key] = " ".join(addr[key].replace("\n", " ").split())
            return addr

        if isinstance(result, dict):
            # Clean customer address
            customer = result.get("customer", {})
            if isinstance(customer, dict) and "address" in customer:
                addr = customer.get("address")
                if isinstance(addr, dict):
                    customer["address"] = getCleanedAddressObject(addr)

            # Clean merchant address
            merchant = result.get("merchant", {})
            if isinstance(merchant, dict) and "address" in merchant:
                maddr = merchant.get("address")
                if isinstance(maddr, dict):
                    merchant["address"] = getCleanedAddressObject(maddr)

            # Clean line item descriptions and titles - replace newlines with spaces
            lineItems = result.get("lineItems", [])
            if isinstance(lineItems, list):
                for item in lineItems:
                    if isinstance(item, dict):
                        # Clean description
                        if "description" in item:
                            desc = item.get("description")
                            if isinstance(desc, str):
                                cleanedDesc = desc.replace("\n", " ")
                                # Normalize multiple spaces
                                cleanedDesc = " ".join(cleanedDesc.split())
                                item["description"] = cleanedDesc
                        # Clean title
                        if "title" in item:
                            title = item.get("title")
                            if isinstance(title, str):
                                cleanedTitle = title.replace("\n", " ")
                                # Normalize multiple spaces
                                cleanedTitle = " ".join(cleanedTitle.split())
                                item["title"] = cleanedTitle
        return result

# Singleton instances for direct use
jobRepository = JobRepository()
retryExecutor = RetryExecutor(jobRepository)
invoiceProcessor = InvoiceProcessor(jobRepository, retryExecutor)
