import io
import logging
from typing import List, Dict, Any
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

logger = logging.getLogger(__name__)

class DriveReader:
    """Manages interactions with the Google Drive API using a Service Account."""
    
    # We only need read-only access to Drive
    SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
    
    def __init__(self, service_account_file: str):
        """Initializes the Google Drive API client using service account credentials.
        
        Args:
            service_account_file (str): Path to the service account credentials JSON file.
            
        Raises:
            Exception: If authentication fails.
        """
        logger.info(f"Initializing Google Drive service client with key: '{service_account_file}'")
        try:
            self.creds = service_account.Credentials.from_service_account_file(
                service_account_file, scopes=self.SCOPES
            )
            # Build the drive service (v3)
            self.service = build('drive', 'v3', credentials=self.creds)
            logger.info("Successfully connected to Google Drive API.")
        except Exception as e:
            logger.error(f"Failed to authenticate with Google Drive using '{service_account_file}': {e}")
            raise e

    def list_pdfs_in_folder(self, folder_id: str) -> List[Dict[str, Any]]:
        """Lists all PDF files in the specified Google Drive folder, handling pagination.
        
        Args:
            folder_id (str): The ID of the target Google Drive folder.
            
        Returns:
            List[Dict[str, Any]]: A list of dicts, where each dict has 'id' and 'name' of the PDF.
            
        Raises:
            Exception: If the listing query fails.
        """
        logger.info(f"Fetching PDF file list from Google Drive folder: '{folder_id}'")
        pdf_files = []
        page_token = None
        
        # Search query parameters:
        # - Parent folder must match folder_id
        # - MIME type must be application/pdf
        # - File must not be trashed
        query = f"'{folder_id}' in parents and mimeType = 'application/pdf' and trashed = false"
        
        try:
            while True:
                # Retrieve files in chunks of up to 1000 (max page size for Drive API)
                response = self.service.files().list(
                    q=query,
                    spaces='drive',
                    fields='nextPageToken, files(id, name)',
                    pageSize=1000,
                    pageToken=page_token
                ).execute()
                
                files = response.get('files', [])
                pdf_files.extend(files)
                logger.info(f"Retrieved {len(files)} files on current page. Total PDFs so far: {len(pdf_files)}")
                
                page_token = response.get('nextPageToken', None)
                if not page_token:
                    break
                    
            logger.info(f"Finished listing folder. Found {len(pdf_files)} PDF files in total.")
            return pdf_files
            
        except Exception as e:
            logger.error(f"Failed to list PDF files in folder '{folder_id}': {e}")
            raise e

    def download_file(self, file_id: str, destination_path: str):
        """Downloads a Google Drive file to a local destination chunk by chunk.
        
        Args:
            file_id (str): The Google Drive file ID to download.
            destination_path (str): The local system path where the downloaded file should be saved.
            
        Raises:
            Exception: If the download fails.
        """
        logger.debug(f"Starting download of file ID '{file_id}' to '{destination_path}'")
        try:
            request = self.service.files().get_media(fileId=file_id)
            
            # Use io.FileIO to write directly to a local file path
            with io.FileIO(destination_path, 'wb') as file_handle:
                # Download in chunks of 10MB to be memory efficient and handle large files
                downloader = MediaIoBaseDownload(file_handle, request, chunksize=1024 * 1024 * 10)
                done = False
                while not done:
                    status, done = downloader.next_chunk()
                    if status:
                        logger.debug(f"Download progress for {file_id}: {int(status.progress() * 100)}%")
                        
            logger.debug(f"Successfully completed download of '{file_id}' to '{destination_path}'")
        except Exception as e:
            logger.error(f"Failed to download Google Drive file ID '{file_id}': {e}")
            raise e
