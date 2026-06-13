import logging
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extracts all text content from a PDF file.
    
    Args:
        pdf_path (str): The absolute or relative path to the local PDF file.
        
    Returns:
        str: The extracted text content from the PDF.
        
    Raises:
        Exception: If PyMuPDF fails to open or parse the PDF.
    """
    logger.debug(f"Opening PDF file for text extraction: '{pdf_path}'")
    doc = None
    try:
        # Open the document
        doc = fitz.open(pdf_path)
        extracted_pages = []
        
        # Iterate through each page and extract text
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            extracted_pages.append(text)
            
        logger.debug(f"Successfully extracted text from {len(doc)} pages of '{pdf_path}'")
        return "\n".join(extracted_pages)
        
    except Exception as e:
        logger.error(f"Error extracting text from PDF '{pdf_path}': {e}")
        raise e
    finally:
        # Ensure the document is closed to release resources
        if doc is not None:
            doc.close()
            logger.debug(f"Closed PDF document reader for '{pdf_path}'")
