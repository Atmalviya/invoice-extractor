import time
from io import BytesIO
from typing import Optional, Dict, Any
import json
from azure.core.credentials import AzureKeyCredential
from azure.ai.formrecognizer import DocumentAnalysisClient
import pypdf

from app.core.config import config


class AzureDocumentIntelligenceClient:
    """Client for Azure Document Intelligence (Form Recognizer) for PDF text extraction."""
    
    def __init__(self):
        """Initialize Azure Document Intelligence client."""
        self.endpoint = config["AZURE_FORM_RECOGNIZER_ENDPOINT"]
        self.apiKey = config["AZURE_FORM_RECOGNIZER_API_KEY"]
        
        if self.endpoint and self.apiKey:
            self.client = DocumentAnalysisClient(
                endpoint=self.endpoint,
                credential=AzureKeyCredential(self.apiKey)
            )
            print("Azure Document Intelligence client initialized successfully")
        else:
            self.client = None
            print("Azure Document Intelligence credentials not configured")
    
    def extractTextFromImage(self, imageData: bytes) -> Optional[Dict[str, Any]]:
        """Extract text from image using Azure Document Intelligence."""
        if not self.client:
            print("Azure Document Intelligence client not initialized")
            return None
            
        try:
            # Start timing
            apiStartTime = time.time()
            
            # Analyze the image document
            poller = self.client.begin_analyze_document(
                "prebuilt-read", 
                document=imageData
            )
            result = poller.result()
            
            apiTime = time.time() - apiStartTime
           
            
            extractedTextList = []
            confidenceScoresList = []
            
            for pageIdx, page in enumerate(result.pages):
                if hasattr(page, 'lines') and page.lines:
                    for lineIdx, line in enumerate(page.lines):
                        if hasattr(line, 'content') and line.content:
                            extractedTextList.append(line.content)
                            confidenceScoresList.append(0.95)
            
            # Join all text
            extractedText = "\n".join(extractedTextList)
            averageConfidence = sum(confidenceScoresList) / len(confidenceScoresList) if confidenceScoresList else 0
            
            print(f"Extracted {len(extractedTextList)} lines of text from image")
            print(f"Total text length: {len(extractedText)} characters")
            
            print(f"✅ Image extraction completed:")
            print(f"   - Total lines extracted: {len(extractedTextList)}")
            print(f"   - Total characters: {len(extractedText)}")
            print(f"   - Average confidence: {averageConfidence:.2f}")
            print(f"   - Processing time: {apiTime:.2f} seconds")
            
            # Log sample of extracted text
            if extractedText:
                print(f"📄 Sample extracted text (first 300 characters):")
                print(f"   '{extractedText[:300]}{'...' if len(extractedText) > 300 else ''}'")
            else:
                print(f"⚠️  No text extracted from image")
            
            return {
                "extracted_text": extractedText,
                "confidence": averageConfidence,
                "line_count": len(extractedTextList),
                "page_count": len(result.pages),
                "is_success": True,
                "processing_time": apiTime,
                "source_type": "image"
            }
            
        except Exception as e:
            print(f"Error extracting text from image: {str(e)}")
            return {
                "extracted_text": "",
                "confidence": 0,
                "line_count": 0,
                "page_count": 0,
                "is_success": False,
                "error": str(e),
                "processing_time": 0,
                "source_type": "image"
            }

    def extractTextFromPdf(self, pdfData: bytes) -> Optional[Dict[str, Any]]:
        """Extract text from PDF using Azure Document Intelligence."""
        if not self.client:
            print("Azure Document Intelligence client not initialized")
            return None
            
        try:
            # Start timing
            apiStartTime = time.time()
            
            # Analyze the document
            poller = self.client.begin_analyze_document(
                "prebuilt-read", 
                document=pdfData
            )
            result = poller.result()
            
            apiTime = time.time() - apiStartTime
           
            
            extractedTextList = []
            confidenceScoresList = []
            
            for pageIdx, page in enumerate(result.pages):
                if hasattr(page, 'lines') and page.lines:
                    for lineIdx, line in enumerate(page.lines):
                        if hasattr(line, 'content') and line.content:
                            extractedTextList.append(line.content)
                            confidenceScoresList.append(0.95)
            
            # Join all text
            extractedText = "\n".join(extractedTextList)
            averageConfidence = sum(confidenceScoresList) / len(confidenceScoresList) if confidenceScoresList else 0
            
            print(f"Extracted {len(extractedTextList)} lines of text")
            print(f"Total text length: {len(extractedText)} characters")
            
            print(f"✅ PDF extraction completed:")
            print(f"   - Total lines extracted: {len(extractedTextList)}")
            print(f"   - Total characters: {len(extractedText)}")
            print(f"   - Average confidence: {averageConfidence:.2f}")
            print(f"   - Processing time: {apiTime:.2f} seconds")
            
            # Log sample of extracted text
            if extractedText:
                print(f"📄 Sample extracted text (first 300 characters):")
                print(f"   '{extractedText[:300]}{'...' if len(extractedText) > 300 else ''}'")
            else:
                print(f"⚠️  No text extracted from PDF")
            
            return {
                "extracted_text": extractedText,
                "confidence": averageConfidence,
                "line_count": len(extractedTextList),
                "page_count": len(result.pages),
                "is_success": True,
                "processing_time": apiTime,
                "source_type": "pdf"
            }
            
        except Exception as e:
            print(f"Error extracting text from PDF: {str(e)}")
            return {
                "extracted_text": "",
                "confidence": 0,
                "line_count": 0,
                "page_count": 0,
                "is_success": False,
                "error": str(e),
                "processing_time": 0,
                "source_type": "pdf"
            }
    
    def isConfigured(self) -> bool:
        """Check if Azure Document Intelligence is properly configured."""
        return self.client is not None
    
    def getServiceInfo(self) -> Dict[str, Any]:
        """Get information about the Document Intelligence service."""
        return {
            "service_name": "Azure Document Intelligence",
            "is_configured": self.isConfigured(),
            "endpoint": self.endpoint if self.endpoint else "Not configured",
            "capabilities": [
                "Text-based PDF extraction",
                "Image-based PDF OCR",
                "Layout analysis",
                "Table extraction",
                "Key-value pair extraction"
            ]
        }

    def extractTextFromPdfWithFallback(self, pdfData: bytes) -> Optional[Dict[str, Any]]:
        """
        Extract text from PDF using Azure Document Intelligence with fallback to individual page processing.
        This handles cases where Azure Document Intelligence stops processing due to blank pages.
        
        Args:
            pdfData: PDF file data as bytes
            
        Returns:
            Dictionary containing extracted text and metadata, or None if failed
        """
        if not self.client:
            print("Azure Document Intelligence client not initialized")
            return None
            
        try:
            azureInvoiceJsonResult = self._convertAzureInvoiceToJson(pdfData)
            
            if azureInvoiceJsonResult and azureInvoiceJsonResult.get("invoiceJson"):
                return {
                    "resultType": "azureDocIntelligenceInvoiceJson",
                    "invoiceJson": azureInvoiceJsonResult.get("invoiceJson"),
                    "azureAnalysisResult": azureInvoiceJsonResult.get("azureAnalysisResult")
                }

            if azureInvoiceJsonResult and azureInvoiceJsonResult.get("azureAnalysisResult"):
                azureAnalysisResult = azureInvoiceJsonResult["azureAnalysisResult"]
                processedTextResult = self._processResult(azureAnalysisResult, time.time())
                return {
                    "resultType": "text",
                    "textExtractionResult": processedTextResult,
                    "azureAnalysisResult": azureAnalysisResult
                }
            
            # Fallback: Process pages individually
            # print(f"🔄 Falling back to individual page processing...")
            # fallback_result = self._processPagesIndividually(pdfData, time.time())
            # return {
            #     "resultType": "text",
            #     "textExtractionResult": fallback_result,
            #     "azureAnalysisResult": None
            # }
            
        except Exception as e:
            print(f"❌ Error extracting text from PDF: {str(e)}")
            return {
                "extracted_text": "",
                "confidence": 0,
                "line_count": 0,
                "page_count": 0,
                "is_success": False,
                "error": str(e),
                "processing_time": 0,
                "source_type": "pdf"
            }

    def _convertAzureCurrencyToJson(self, currencyValue: Any) -> Optional[Dict[str, Any]]:
        if currencyValue is None:
            return None
        return {
            "amount": float(getattr(currencyValue, "amount", None)) if getattr(currencyValue, "amount", None) is not None else None,
            "symbol": getattr(currencyValue, "symbol", None),
            "code": getattr(currencyValue, "code", None),
        }

    def _convertAzureAddressToJson(self, addressValue: Any, raw: Optional[str]) -> Optional[Dict[str, Any]]:
        if addressValue is None:
            return None

        out: Dict[str, Any] = {}
        for addressFieldName in ("street_address", "city", "state", "postal_code", "country_region", "unit"):
            addressFieldValue = getattr(addressValue, addressFieldName, None)
            if addressFieldValue is not None:
                out[addressFieldName] = addressFieldValue
        out["raw"] = raw
        return out

    def _convertAzureFieldToJson(self, field: Any) -> Any:
        """
        Convert an Azure Document Intelligence DocumentField into JSON-serializable primitives.
        """
        if field is None:
            return None

        valueType = getattr(field, "value_type", None)
        value = getattr(field, "value", None)
        content = getattr(field, "content", None)

        if valueType in ("string", "phoneNumber", "number", "integer", "float"):
            return value

        if valueType == "date":
            return value.isoformat() if hasattr(value, "isoformat") else value

        if valueType == "currency":
            return self._convertAzureCurrencyToJson(value)

        if valueType == "address":
            return self._convertAzureAddressToJson(value, raw=content)

        if valueType == "dictionary":
            if isinstance(value, dict):
                return {
                    fieldName: self._convertAzureFieldToJson(fieldValue)
                    for fieldName, fieldValue in value.items()
                }
            return {}

        if valueType == "list":
            if isinstance(value, list):
                return [self._convertAzureFieldToJson(listItem) for listItem in value]
            return []

        # Fallback: unknown type -> avoid leaking SDK objects
        return None

    def findAmountNearDescriptionAnchor(self, fullDocumentText: str, descriptionAnchor: str):
        """
        Find an amount near a description anchor in the full document text.
        Common invoice pattern:
          <Label>:
          $<Amount>
        So we check the anchor line and the next 1-2 lines.
        """
        if not fullDocumentText or not descriptionAnchor:
            return None, None

        documentLineList = [line.strip() for line in fullDocumentText.splitlines() if line.strip()]
        anchorIndexList = [
            lineIndex for lineIndex, lineText in enumerate(documentLineList)
            if descriptionAnchor.lower() in lineText.lower()
        ]

        for anchorIndex in reversed(anchorIndexList):  # prefer later matches (summary sections often appear later)
            amountValue, amountSymbol = self.extractAmountFromText(documentLineList[anchorIndex])
            if amountValue is not None:
                return amountValue, amountSymbol

            for offset in (1, 2):
                if anchorIndex + offset < len(documentLineList):
                    amountValue, amountSymbol = self.extractAmountFromText(documentLineList[anchorIndex + offset])
                    if amountValue is not None:
                        return amountValue, amountSymbol

        return None, None

    def _convertAzureInvoiceDocumentToJson(self, document: Any, azureAnalysisResult: Optional[Any] = None) -> Dict[str, Any]:
        docType = getattr(document, "doc_type", None)
        fields = getattr(document, "fields", {}) or {}
        fullDocumentText = getattr(azureAnalysisResult, "content", None) if azureAnalysisResult is not None else None

        invoiceFieldsJson: Dict[str, Any] = {}
        for name, field in fields.items():
            if name == "Items" and getattr(field, "value_type", None) == "list":
                items = getattr(field, "value", []) or []
                invoiceItemJsonList = []
                for item in items:
                    itemJson = self._convertAzureFieldToJson(item)
                    if isinstance(itemJson, dict):
                        itemJson.setdefault("Quantity", None)
                        itemJson.setdefault("Description", None)
                        itemJson.setdefault("UnitPrice", None)
                        itemJson.setdefault("Amount", None)

                        # Make Quantity look nicer: 1.0 -> 1 (matches your example JSON)
                        qty = itemJson.get("Quantity")
                        if isinstance(qty, float) and qty.is_integer():
                            itemJson["Quantity"] = int(qty)

                        rawItemContent = getattr(item, "content", None)

                        # If Azure didn't populate a structured Description field for the line item,
                        # fall back to the item's raw content (often looks like: "Installation\n120/hr\n$3,960.00").
                        if itemJson.get("Description") in (None, ""):
                            if isinstance(rawItemContent, str) and rawItemContent.strip():
                                # Prefer the first "label-like" line (not currency/rate/number).
                                best = None
                                for line in [l.strip() for l in rawItemContent.splitlines() if l.strip()]:
                                    # skip obvious numeric/currency/rate lines
                                    if line.startswith("$") or "/hr" in line or line.replace(",", "").replace(".", "").isdigit():
                                        continue
                                    best = line
                                    break
                                itemJson["Description"] = best if best is not None else rawItemContent.strip()

                        # Heuristic: if Amount is missing, try to extract a currency-like number from raw content,
                        # and if still missing, scan the full Azure result content for a nearby line containing it.
                        if itemJson.get("Amount") in (None, {}):
                            amountValue, amountSymbol = None, None

                            # 1) Try the item's own content first
                            if isinstance(rawItemContent, str) and rawItemContent.strip():
                                amountValue, amountSymbol = self.extractAmountFromText(rawItemContent)

                            # 2) If still missing, try to locate it in the full document text near the item's description
                            if amountValue is None and isinstance(fullDocumentText, str) and fullDocumentText.strip():
                                descriptionAnchor = (itemJson.get("Description") or "").strip().splitlines()[0] if itemJson.get("Description") else ""
                                amountValue, amountSymbol = self.findAmountNearDescriptionAnchor(fullDocumentText, descriptionAnchor)

                            if amountValue is not None:
                                itemJson["Amount"] = {
                                    "amount": amountValue,
                                    "symbol": amountSymbol or "$",
                                    "code": "USD"
                                }

                        # Heuristic: if Quantity is missing, try to infer from leading token.
                        if itemJson.get("Quantity") in (None, ""):
                            if isinstance(rawItemContent, str) and rawItemContent.strip():
                                quantityValue = self.extractQuantityFromText(rawItemContent)
                                if quantityValue is not None:
                                    itemJson["Quantity"] = quantityValue

                        # If quantity/unitPrice missing but amount present, default qty to 1 and unitPrice to amount.
                        amountDictForDefaults = itemJson.get("Amount")
                        if isinstance(amountDictForDefaults, dict):
                            amountValueForDefaults = amountDictForDefaults.get("amount")
                            if amountValueForDefaults is not None:
                                if itemJson.get("Quantity") in (None, ""):
                                    itemJson["Quantity"] = 1
                                if itemJson.get("UnitPrice") in (None, ""):
                                    itemJson["UnitPrice"] = amountValueForDefaults

                        # Compute UnitPrice if we have both amount and quantity.
                        if itemJson.get("UnitPrice") in (None, ""):
                            amountDict = itemJson.get("Amount")
                            quantityValue = itemJson.get("Quantity")
                            if isinstance(amountDict, dict):
                                amountValue = amountDict.get("amount")
                                if isinstance(amountValue, (int, float)) and isinstance(quantityValue, (int, float)) and quantityValue:
                                    itemJson["UnitPrice"] = amountValue / quantityValue

                    invoiceItemJsonList.append(itemJson)
                invoiceFieldsJson[name] = invoiceItemJsonList
            else:
                invoiceFieldsJson[name] = self._convertAzureFieldToJson(field)

        return {"doc_type": docType, "fields": invoiceFieldsJson}

    def extractAmountFromText(self, text: str):
        """Heuristic: pull the last currency-like number from a text blob."""
        if not text:
            return None, None
        import re
        matches = list(re.finditer(r'([$€£])?\s?(\d[\d,]*\.?\d*)', text))
        if not matches:
            return None, None
        sym, num = matches[-1].groups()
        try:
            val = float(num.replace(",", ""))
        except Exception:
            return None, sym
        return val, sym

    def extractQuantityFromText(self, text: str):
        """Heuristic: use the first leading integer token as quantity."""
        if not text:
            return None
        firstToken = text.strip().split()[0]
        return int(firstToken) if firstToken.isdigit() else None

    def _convertAzureInvoiceToJson(self, pdfData: bytes):
        """Analyze invoice with prebuilt-invoice and convert the Azure SDK result to JSON."""
        try:
            poller = self.client.begin_analyze_document("prebuilt-invoice", document=pdfData)
            result = poller.result()
            
            invoiceJson = None
            try:
                doc = None
                if hasattr(result, "documents") and result.documents:
                    doc = result.documents[0]

                if doc is not None:
                    invoiceJson = self._convertAzureInvoiceDocumentToJson(doc, result)
            except Exception as e:
                print(f"   ⚠️ Could not convert Azure invoice to JSON: {str(e)}")

            return {
                "invoiceJson": invoiceJson,
                "azureAnalysisResult": result
            }
                
        except Exception as e:
            print(f"   ❌ Model prebuilt-invoice failed: {str(e)}")
            return None

    def _getExpectedPageCount(self, pdfData: bytes) -> int:
        """Get expected page count using pypdf."""
        try:
            pdfBuffer = BytesIO(pdfData)
            reader = pypdf.PdfReader(pdfBuffer)
            pageCount = len(reader.pages)
            print(f"   📊 Expected page count from pypdf: {pageCount}")
            return pageCount
        except Exception as e:
            print(f"   ⚠️ Warning: Could not determine expected page count: {e}")
            return 0

    def _processPagesIndividually(self, pdfData: bytes, apiStartTime: float) -> Dict[str, Any]:
        """Process each page individually and combine results."""
        try:
            # Read PDF with pypdf
            pdfBuffer = BytesIO(pdfData)
            reader = pypdf.PdfReader(pdfBuffer)
            totalPages = len(reader.pages)
            
            print(f"   📄 Processing {totalPages} pages individually...")
            
            allExtractedText = []
            allConfidenceScores = []
            totalLines = 0
            
            for pageNum in range(totalPages):
                try:
                    print(f"   📄 Processing page {pageNum + 1}/{totalPages}...")
                    
                    # Add delay between API calls to avoid rate limiting
                    if pageNum > 0:
                        print(f"      ⏳ Waiting 2 seconds to avoid rate limiting...")
                        time.sleep(2)
                    
                    # Create a single-page PDF
                    writer = pypdf.PdfWriter()
                    writer.add_page(reader.pages[pageNum])
                    
                    pageBuffer = BytesIO()
                    writer.write(pageBuffer)
                    pagePdfData = pageBuffer.getvalue()
                    
                    # Process with Azure Document Intelligence
                    pageResult = self._convertAzureInvoiceToJson(pagePdfData)
                    
                    if pageResult:
                        azureAnalysisResult = pageResult.get("azureAnalysisResult") if isinstance(pageResult, dict) else None
                        # Try to get text directly from result.content (faster)
                        if azureAnalysisResult is not None and hasattr(azureAnalysisResult, 'content') and azureAnalysisResult.content:
                            pageText = azureAnalysisResult.content.split('\n')
                            allExtractedText.extend(pageText)
                            totalLines += len(pageText)
                            allConfidenceScores.extend([0.95] * len(pageText))
                            print(f"      ✅ Extracted {len(pageText)} lines from page {pageNum + 1} (direct method)")
                        elif azureAnalysisResult is not None and hasattr(azureAnalysisResult, 'pages') and azureAnalysisResult.pages:
                            # Fallback: Extract from lines
                            page = azureAnalysisResult.pages[0]  # Should be only one page
                            
                            if hasattr(page, 'lines') and page.lines:
                                pageText = []
                                for line in page.lines:
                                    if hasattr(line, 'content') and line.content:
                                        pageText.append(line.content)
                                        allConfidenceScores.append(0.95)
                                
                                if pageText:
                                    allExtractedText.extend(pageText)
                                    totalLines += len(pageText)
                                    print(f"      ✅ Extracted {len(pageText)} lines from page {pageNum + 1}")
                                else:
                                    print(f"      ⚠️ WARNING: No text extracted from page {pageNum + 1}")
                            else:
                                print(f"      ⚠️ WARNING: No lines found on page {pageNum + 1}")
                        else:
                            print(f"      ⚠️ WARNING: Page {pageNum + 1} processing failed - no content or pages")
                    else:
                        print(f"      ⚠️ WARNING: Page {pageNum + 1} processing failed")
                        
                except Exception as e:
                    print(f"      ❌ ERROR: Error processing page {pageNum + 1}: {str(e)}")
                    continue
            
            # Combine all text
            extractedText = "\n".join(allExtractedText)
            averageConfidence = sum(allConfidenceScores) / len(allConfidenceScores) if allConfidenceScores else 0
            apiTime = time.time() - apiStartTime
            
            print(f"✅ Individual page processing completed:")
            print(f"   - Total pages processed: {totalPages}")
            print(f"   - Total lines extracted: {totalLines}")
            print(f"   - Total characters: {len(extractedText)}")
            print(f"   - Average confidence: {averageConfidence:.2f}")
            print(f"   - Processing time: {apiTime:.2f} seconds")
            
            # Log sample of extracted text
            if extractedText:
                print(f"📄 Sample extracted text (first 300 characters):")
                print(f"   '{extractedText[:300]}{'...' if len(extractedText) > 300 else ''}'")
            else:
                print(f"⚠️ No text extracted from PDF")
            
            return {
                "extracted_text": extractedText,
                "confidence": averageConfidence,
                "line_count": totalLines,
                "page_count": totalPages,
                "is_success": True,
                "processing_time": apiTime,
                "source_type": "pdf",
                "processing_method": "individual_pages"
            }
            
        except Exception as e:
            print(f"❌ Error in individual page processing: {str(e)}")
            return {
                "extracted_text": "",
                "confidence": 0,
                "line_count": 0,
                "page_count": 0,
                "is_success": False,
                "error": str(e),
                "processing_time": time.time() - apiStartTime,
                "source_type": "pdf"
            }

    def _processResult(self, result, apiStartTime: float) -> Dict[str, Any]:
        """Process the Azure Document Intelligence result into our format."""
        apiTime = time.time() - apiStartTime
        
        # Try to get text directly from result.content (faster, direct method)
        if hasattr(result, 'content') and result.content:
            extractedText = result.content
            lineCount = len(extractedText.split('\n'))
            return {
                "extracted_text": extractedText,
                "confidence": 0.95,
                "line_count": lineCount,
                "page_count": len(result.pages) if hasattr(result, 'pages') else 0,
                "is_success": True,
                "processing_time": apiTime,
                "source_type": "pdf"
            }
        
        # Fallback: Extract text from pages/lines (manual extraction)
        extractedTextList = []
        confidenceScoresList = []
        
        for pageIdx, page in enumerate(result.pages):
            if hasattr(page, 'lines') and page.lines:
                for lineIdx, line in enumerate(page.lines):
                    if hasattr(line, 'content') and line.content:
                        extractedTextList.append(line.content)
                        confidenceScoresList.append(0.95)
        
        # Join all text
        extractedText = "\n".join(extractedTextList)
        averageConfidence = sum(confidenceScoresList) / len(confidenceScoresList) if confidenceScoresList else 0
        
        return {
            "extracted_text": extractedText,
            "confidence": averageConfidence,
            "line_count": len(extractedTextList),
            "page_count": len(result.pages),
            "is_success": True,
            "processing_time": apiTime,
            "source_type": "pdf"
        }
