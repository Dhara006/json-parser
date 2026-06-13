import os
import sys
import json
import logging
import tempfile
import re
from datetime import datetime

from config import Config
from drive_reader import DriveReader
from pdf_parser import extract_text_from_pdf

# Setup logging function to output both to a log file and to console
def setup_logging(log_level_str: str):
    log_level = getattr(logging, log_level_str, logging.INFO)
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # Clear existing handlers to prevent duplicate logging
    if logger.hasHandlers():
        logger.handlers.clear()
        
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s")
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.FileHandler("pdf_processor.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

setup_logging("INFO")  # Bootstrapping logging; will update after config load
logger = logging.getLogger(__name__)

def sanitize_filename(filename: str) -> str:
    """Sanitizes file name to prevent filesystem issues with invalid characters.
    
    Args:
        filename (str): The original filename.
        
    Returns:
        str: Sanitized filename.
    """
    # Replace characters that are invalid or problematic in standard filesystems: / \ ? % * : | " < >
    sanitized = re.sub(r'[\\/*?:<>|"]', '_', filename)
    return sanitized

def process_pdf_file(drive_reader: DriveReader, file_info: dict, output_dir: str, temp_dir: str) -> bool:
    """Downloads a single PDF, extracts its text, saves it as JSON, and cleans up temp files.
    
    Args:
        drive_reader (DriveReader): The instantiated Google Drive reader.
        file_info (dict): The file metadata containing 'id' and 'name'.
        output_dir (str): Directory where the output JSON will be saved.
        temp_dir (str): Directory to save temporary PDFs.
        
    Returns:
        bool: True if processing succeeded, False otherwise.
    """
    file_id = file_info.get("id")
    file_name = file_info.get("name", "unnamed.pdf")
    
    # Skip files that aren't actually PDFs (extra precaution)
    if not file_name.lower().endswith(".pdf"):
        logger.warning(f"Skipping non-PDF file: '{file_name}' (ID: {file_id})")
        return False
        
    logger.info(f"Processing PDF: '{file_name}' (ID: {file_id})")
    
    # Define paths
    temp_pdf_path = os.path.join(temp_dir, f"{file_id}.pdf")
    
    # Format output JSON name
    base_name = file_name[:-4] if file_name.lower().endswith(".pdf") else file_name
    sanitized_base_name = sanitize_filename(base_name)
    json_filename = f"{sanitized_base_name}_{file_id}.json"
    output_json_path = os.path.join(output_dir, json_filename)
    
    try:
        # Step 1: Download PDF to temporary location
        drive_reader.download_file(file_id, temp_pdf_path)
        
        # Step 2: Extract text from PDF
        extracted_text = extract_text_from_pdf(temp_pdf_path)
        
        # Step 3: Format the JSON structure
        json_data = {
            "file_name": file_name,
            "source_file_id": file_id,
            "original_pdf_link": f"https://drive.google.com/file/d/{file_id}/view",
            "content": extracted_text
        }
        
        # Step 4: Write JSON file
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
            
        logger.info(f"Successfully converted and saved JSON: '{json_filename}'")
        return True
        
    except Exception as e:
        logger.error(f"Failed to process file '{file_name}' (ID: {file_id}): {e}", exc_info=True)
        return False
        
    finally:
        # Step 5: Clean up downloaded temporary file
        if os.path.exists(temp_pdf_path):
            try:
                os.remove(temp_pdf_path)
                logger.debug(f"Cleaned up temporary file: '{temp_pdf_path}'")
            except Exception as e:
                logger.warning(f"Could not delete temporary file '{temp_pdf_path}': {e}")

def main():
    logger.info("Starting Google Drive PDF to JSON Processor...")
    
    # 1. Load and validate configurations
    try:
        Config.validate()
        # Re-initialize logging with configured level
        setup_logging(Config.LOG_LEVEL)
        logger.info("Configuration validated and logging configured.")
    except ValueError as e:
        logger.critical(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Initialization error: {e}")
        sys.exit(1)
        
    # Check if the service account credentials file exists before attempting initialization
    if not os.path.exists(Config.SERVICE_ACCOUNT_FILE):
        logger.critical(
            f"Service account file '{Config.SERVICE_ACCOUNT_FILE}' is missing. "
            "Please check setup instructions and place your service account file in the workspace directory."
        )
        sys.exit(1)
        
    # Create temporary directory inside output or system temp directory
    temp_dir = os.path.join(Config.OUTPUT_DIR, ".temp_downloads")
    os.makedirs(temp_dir, exist_ok=True)
    
    success_count = 0
    fail_count = 0
    
    start_time = datetime.now()
    
    try:
        # 2. Initialize Drive Reader
        drive_reader = DriveReader(Config.SERVICE_ACCOUNT_FILE)
        
        # 3. Retrieve PDF list
        pdf_list = drive_reader.list_pdfs_in_folder(Config.DRIVE_FOLDER_ID)
        total_files = len(pdf_list)
        
        if total_files == 0:
            logger.info("No PDF files found in the specified Google Drive folder.")
            return
            
        logger.info(f"Starting processing of {total_files} PDF files...")
        
        # 4. Iterate and process each PDF file
        for idx, file_info in enumerate(pdf_list, start=1):
            success = process_pdf_file(drive_reader, file_info, Config.OUTPUT_DIR, temp_dir)
            if success:
                success_count += 1
            else:
                fail_count += 1
                
            # Log progress details
            progress_pct = (idx / total_files) * 100
            print(
                f"\rProgress: {idx}/{total_files} ({progress_pct:.1f}%) | "
                f"Succeeded: {success_count} | Failed: {fail_count}",
                end="",
                flush=True
            )
        
        # Newline after progress loop prints
        print()
        
    except Exception as e:
        logger.critical(f"Processor encountered a critical error: {e}", exc_info=True)
    finally:
        # Clean up temporary downloads directory
        if os.path.exists(temp_dir):
            try:
                os.rmdir(temp_dir)
                logger.debug(f"Removed temporary directory '{temp_dir}'")
            except Exception:
                # Directory might not be empty if some temp files failed to delete
                logger.warning(f"Could not remove temporary directory '{temp_dir}'. It might not be empty.")
                
        duration = datetime.now() - start_time
        logger.info("Processing job completed.")
        logger.info(f"Total PDFs found: {success_count + fail_count}")
        logger.info(f"Successfully processed: {success_count}")
        logger.info(f"Failed: {fail_count}")
        logger.info(f"Time elapsed: {duration}")

if __name__ == "__main__":
    main()
