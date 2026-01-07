import os
import PyPDF2
import pandas as pd  # For Excel
import pytesseract  # For Images
from PIL import Image  # For Images
from django.conf import settings

# NOTE: If you are on Windows, you might need to point to your tesseract.exe
# Uncomment the line below and update the path if OCR gives you errors later:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text_from_file(document_path):
    """
    Universal Extractor:
    - Detects file type by extension.
    - Standardizes all tabular data (Excel/CSV) into CSV String format.
    - Fallback: Tries to read any unknown file as plain text.
    """
    ext = os.path.splitext(document_path)[1].lower()

    try:
        # 1. Handle PDFs
        if ext == '.pdf':
            return extract_pdf(document_path)
        
        # 2. Handle Excel (Standardize to CSV string)
        elif ext in ['.xlsx', '.xls']:
            return extract_excel(document_path)
        
        # 3. Handle CSV (Clean it)
        elif ext == '.csv':
            return extract_csv(document_path)
            
        # 4. Handle Images (OCR)
        elif ext in ['.png', '.jpg', '.jpeg']:
            return extract_image(document_path)
        
        # 5. UNIVERSAL FALLBACK (Logs, JSON, TXT, XML)
        else:
            return extract_plain_text(document_path)

    except Exception as e:
        return f"Error extracting data: {str(e)}"

def extract_pdf(path):
    text = ""
    try:
        with open(path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        
        # If PDF has no text (it's a scanned image), warn the user
        if not text.strip():
            return "[WARNING: PDF appears to be an image. Text extraction failed. OCR required.]"
        return text
    except Exception as e:
        return f"PDF Error: {str(e)}"

def extract_excel(path):
    try:
        # Read Excel and convert to CSV string (Cleaner for Analyzer)
        # index=False removes the row numbers (0, 1, 2)
        df = pd.read_excel(path)
        return df.to_csv(index=False)
    except Exception as e:
        return f"Excel Error: {str(e)}"

def extract_csv(path):
    try:
        # Read CSV and re-export to ensure standard formatting
        df = pd.read_csv(path)
        return df.to_csv(index=False)
    except Exception as e:
        # Fallback: Read as plain text if pandas fails
        return extract_plain_text(path)

def extract_image(path):
    try:
        image = Image.open(path)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        return f"OCR Error: {str(e)} (Is Tesseract installed?)"

def extract_plain_text(path):
    """
    Last Resort: Try to read the file as a simple text file.
    Great for .txt, .log, .json, .xml, .py, .md
    """
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        return f"Could not read file as text: {str(e)}"