# Google Drive PDF to JSON Parser

This Python utility downloads PDF files from a specified Google Drive folder, extracts their text using **PyMuPDF**, and saves them as individual JSON files containing metadata and the text content.

## Features
- **Efficient Pagination**: Handles folders containing hundreds or thousands of files by using the Google Drive pagination mechanism.
- **Resilient Execution**: Continues processing if a single PDF download or parsing fails, keeping a count of successes/failures.
- **Optimized Download**: Downloads PDFs to a temporary directory in chunks to save memory and deletes them immediately after text extraction.
- **Robust Logging**: Writes detailed execution logs to `pdf_processor.log` and displays real-time progress in the terminal.

---

## 1. Google Drive API Setup Steps

To connect this script to your Google Drive folder, you must create a Service Account and grant it access to the folder.

### Step 1: Create a Google Cloud Project
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Click the project dropdown in the top bar and select **New Project**.
3. Name your project (e.g., `PDF-to-JSON-Parser`) and click **Create**.

### Step 2: Enable the Google Drive API
1. In the sidebar, navigate to **APIs & Services** > **Library**.
2. Search for **Google Drive API** and click on it.
3. Click **Enable**.

### Step 3: Create a Service Account & Credentials JSON
1. Navigate to **APIs & Services** > **Credentials**.
2. Click **+ Create Credentials** at the top and select **Service Account**.
3. Fill in the name and details, then click **Create and Continue**.
4. Skip the optional role/access steps and click **Done**.
5. Find your new service account in the **Service Accounts** list and click its email address to edit details.
6. Switch to the **Keys** tab.
7. Click **Add Key** > **Create new key**.
8. Select **JSON** as the format and click **Create**.
9. A credentials JSON file will be downloaded to your computer.
10. Rename this file to `service_account.json` and move it to the root directory of this project.

### Step 4: Share your Google Drive Folder with the Service Account
1. Open the Google Drive folder containing your PDFs in your browser.
2. Note down the folder ID from the URL. For example, if the URL is `https://drive.google.com/drive/folders/1A2b3C4d5E6f7G8h9I0j`, the Folder ID is `1A2b3C4d5E6f7G8h9I0j`.
3. Click the **Share** button for the folder.
4. Copy the service account email (found in your `service_account.json` under `"client_email"` or in GCP Console) and paste it into the sharing box.
5. Ensure the permission is set to at least **Viewer** (Read access) and click **Send / Share**.

---

## 2. Project Installation & Setup

### Step 1: Clone or Open the Project
Ensure you are in the project folder containing the files:
```
project/
├── main.py
├── drive_reader.py
├── pdf_parser.py
├── config.py
├── requirements.txt
├── .env
├── service_account.json
└── output_json/
```

### Step 2: Create a Virtual Environment (Recommended)
Open your terminal and run:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```

### Step 4: Configure the Environment Variables
1. Copy or rename the `.env` template:
   ```bash
   cp .env.example .env  # (Or edit the existing .env directly)
   ```
2. Open `.env` in a text editor and fill in your Google Drive folder ID:
   ```env
   DRIVE_FOLDER_ID=your_actual_google_drive_folder_id_here
   SERVICE_ACCOUNT_FILE=service_account.json
   OUTPUT_DIR=output_json
   LOG_LEVEL=INFO
   ```

---

## 3. Running the Script

Once the `service_account.json` is in place and the `.env` is configured, execute the script:
```bash
python main.py
```

### Terminal Output Example:
```
2026-06-13 14:30:00,105 - INFO - [main.py:121] - Starting Google Drive PDF to JSON Processor...
2026-06-13 14:30:00,112 - INFO - [main.py:128] - Configuration validated and logging configured.
2026-06-13 14:30:00,114 - INFO - [drive_reader.py:22] - Initializing Google Drive service client with key: 'service_account.json'
2026-06-13 14:30:00,850 - INFO - [drive_reader.py:30] - Successfully connected to Google Drive API.
2026-06-13 14:30:00,851 - INFO - [drive_reader.py:44] - Fetching PDF file list from Google Drive folder: '1A2b3C4d5E6f7G8h9I0j'
2026-06-13 14:30:01,420 - INFO - [drive_reader.py:61] - Retrieved 3 files on current page. Total PDFs so far: 3
2026-06-13 14:30:01,421 - INFO - [drive_reader.py:67] - Finished listing folder. Found 3 PDF files in total.
2026-06-13 14:30:01,421 - INFO - [main.py:165] - Starting processing of 3 PDF files...
2026-06-13 14:30:01,422 - INFO - [main.py:73] - Processing PDF: 'Sample_Invoice.pdf' (ID: 1x9y...)
Progress: 1/3 (33.3%) | Succeeded: 1 | Failed: 0
```

---

## 4. Example Output JSON Structure

For a PDF named `Sample_Invoice.pdf` with ID `1x9y8z...`, a file named `Sample_Invoice_1x9y8z....json` will be saved in `output_json/`:

```json
{
  "file_name": "Sample_Invoice.pdf",
  "source_file_id": "1x9y8z2w_abc123",
  "original_pdf_link": "https://drive.google.com/file/d/1x9y8z2w_abc123/view",
  "content": "INVOICE\nInvoice Number: INV-9982\nDate: 2026-06-12\n\nDescription\tAmount\nConsulting Services\t$1,200.00\nTotal Due:\t$1,200.00\n\nThank you for your business!"
}
```

---

## 5. Troubleshooting & Logs

- **Log File**: Details about every download, page processing, file skipping, or failure will be appended to `pdf_processor.log` in the root folder.
- **Permission Errors**: If the script logs HTTP 403 / 404 errors when accessing the folder, make sure the folder ID in `.env` is correct, and that you have shared the folder with the service account email (usually ends with `@...iam.gserviceaccount.com`) as a **Viewer**.
