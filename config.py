import os
import logging
from dotenv import load_dotenv

# Set up simple bootstrapping log for config issues
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class to load and validate application configurations."""
    
    DRIVE_FOLDER_ID = os.getenv("DRIVE_FOLDER_ID")
    SERVICE_ACCOUNT_FILE = os.getenv("SERVICE_ACCOUNT_FILE", "service_account.json")
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output_json")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

    @classmethod
    def validate(cls):
        """Validates configuration parameters.
        
        Raises:
            ValueError: If critical environment variables are missing or misconfigured.
        """
        # Validate DRIVE_FOLDER_ID
        if not cls.DRIVE_FOLDER_ID or cls.DRIVE_FOLDER_ID == "your_google_drive_folder_id_here":
            raise ValueError(
                "DRIVE_FOLDER_ID is missing or set to the placeholder in the .env file. "
                "Please configure a valid Google Drive folder ID."
            )

        # Validate SERVICE_ACCOUNT_FILE exists
        if not os.path.exists(cls.SERVICE_ACCOUNT_FILE):
            logger.warning(
                f"Service account file '{cls.SERVICE_ACCOUNT_FILE}' was not found. "
                f"Please ensure it is placed in the project directory before running."
            )

        # Ensure output directory exists
        if not os.path.exists(cls.OUTPUT_DIR):
            try:
                os.makedirs(cls.OUTPUT_DIR, exist_ok=True)
                logger.info(f"Created output directory: '{cls.OUTPUT_DIR}'")
            except Exception as e:
                raise OSError(f"Could not create output directory '{cls.OUTPUT_DIR}': {e}")
