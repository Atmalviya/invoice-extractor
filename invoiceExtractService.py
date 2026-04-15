import pypdf

from app.clients.azureDocumentIntelligenceClient import AzureDocumentIntelligenceClient


class InvoiceExtractService:
    """Service for extracting content from invoices using Azure Document Intelligence."""

    def __init__(self):
        self.docIntelligenceClient = AzureDocumentIntelligenceClient()

    def isPdfTextExtractable(self, pdfPath: str) -> bool:
        """Check if PDF has extractable text layer."""
        try:
            return self._extractPdfText(pdfPath)
        except Exception as e:
            print(f"Error processing PDF: {e}")
            return False

    def _extractPdfText(self, pdfPath: str) -> bool:
        """Extract text from PDF and check if meaningful content exists."""
        with open(pdfPath, 'rb') as file:
            reader = pypdf.PdfReader(file)
            extractedText = self._readAllPages(reader)
            return len(extractedText.strip()) > 0

    def _readAllPages(self, reader) -> str:
        """Read text from all PDF pages."""
        extractedText = ''
        pageCount = len(reader.pages)
        print(f"🔍 Reading {pageCount} pages from PDF...")
        
        for pageNum, page in enumerate(reader.pages, 1):
            pageText = page.extract_text()
            if pageText:
                extractedText += pageText + '\n\n'  # Add separator between pages
                print(f"📄 Page {pageNum}/{pageCount}: extracted {len(pageText)} characters")
        
        print(f"✅ Total extracted text: {len(extractedText)} characters from {pageCount} pages")
        return extractedText


    def _extractPdfTextDirect(self, pdfPath: str) -> str:
        """Direct text extraction from PDF using pypdf (fast method for text-based PDFs)."""
        print("🔍 Using pypdf for direct text extraction...")
        with open(pdfPath, 'rb') as file:
            reader = pypdf.PdfReader(file)
            extractedText = self._readAllPages(reader)
            print(f"✅ pypdf extracted {len(extractedText)} characters")
            return extractedText

    def extractPdfWithDocumentIntelligence(self, pdfPath: str) -> str:
        """
        Extract text from image-based PDF using Azure Document Intelligence with fallback.
        Used when pypdf cannot extract text (image-based PDFs).
        This method handles cases where Azure Document Intelligence stops processing due to blank pages.
        
        Args:
            pdfPath: Path to the PDF file
            
        Returns:
            Extracted text as string
        """
        try:
            # Read PDF file as bytes
            with open(pdfPath, 'rb') as file:
                pdfData = file.read()
            
        
            result = self.docIntelligenceClient.extractTextFromPdfWithFallback(pdfData)
           
            if result and getattr(result, "get", None) and result.get("resultType"):
                return result

            errorMsg = None
            if isinstance(result, dict):
                errorMsg = result.get("error")
            if not errorMsg:
                errorMsg = "No result"
            print(f"❌ Document Intelligence failed: {errorMsg}")
            raise Exception(f"Document Intelligence extraction failed: {errorMsg}")
                
        except Exception as e:
            print(f"❌ Error in Document Intelligence extraction: {e}")
            raise Exception(f"Document Intelligence extraction failed: {e}")
    
    def extractImageWithDocumentIntelligence(self, imagePath: str) -> str:
        """
        Extract text from image using Azure Document Intelligence.
        
        Args:
            imagePath: Path to the image file
            
        Returns:
            Extracted text as string
        """
        try:
            # Read image file as bytes
            with open(imagePath, 'rb') as file:
                imageData = file.read()
            
            # Use Document Intelligence to extract text
            result = self.docIntelligenceClient.extractTextFromImage(imageData)
            
            if result and result.get("is_success"):
                print(f"✅ Document Intelligence extracted {result.get('line_count', 0)} lines from image")
                print(f"📄 Processed {result.get('page_count', 0)} pages")
                print(f"⏱️ Processing time: {result.get('processing_time', 0):.2f} seconds")
                return result.get("extracted_text", "")
            else:
                errorMsg = result.get("error", "Unknown error") if result else "No result"
                print(f"❌ Document Intelligence failed for image: {errorMsg}")
                raise Exception(f"Document Intelligence extraction failed for image: {errorMsg}")
                
        except Exception as e:
            print(f"❌ Error in Document Intelligence image extraction: {e}")
            raise Exception(f"Document Intelligence image extraction failed: {e}")
    
    def isDocumentIntelligenceAvailable(self) -> bool:
        """
        Check if Azure Document Intelligence is available and configured.
        
        Returns:
            True if available, False otherwise
        """
        return self.docIntelligenceClient.isConfigured()

