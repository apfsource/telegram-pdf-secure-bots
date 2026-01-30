"""
Validators for file type, size, page count, and password validation.
All validation rules are as per PRD.md specifications.
"""

import os
import logging
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from telegram import Document

load_dotenv()

logger = logging.getLogger(__name__)

# Load configuration from environment
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 20971520))  # 20MB default
MAX_PAGES = int(os.getenv("MAX_PAGES", 100))

# Password constraints
MIN_PASSWORD_LENGTH = 6
MAX_PASSWORD_LENGTH = 16


def is_pdf_file(document: Document) -> bool:
    """
    Check if the document is a PDF file.
    
    Args:
        document: Telegram document object
        
    Returns:
        True if the file is a PDF, False otherwise
    """
    if document is None:
        return False
    
    # Check MIME type
    if document.mime_type == "application/pdf":
        return True
    
    # Fallback: check file extension
    if document.file_name and document.file_name.lower().endswith(".pdf"):
        return True
    
    return False


def check_file_size(document: Document) -> tuple[bool, str]:
    """
    Check if the file size is within the allowed limit.
    Check is performed BEFORE download as per PRD.
    
    Args:
        document: Telegram document object
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if document.file_size is None:
        return True, ""  # If size unknown, proceed and check after download
    
    if document.file_size > MAX_FILE_SIZE:
        size_mb = MAX_FILE_SIZE / (1024 * 1024)
        return False, f"20MB se badi file allowed nahi. Max file size {size_mb:.0f}MB allowed."
    
    return True, ""


def check_page_count(file_path: str) -> tuple[bool, str]:
    """
    Check if the PDF page count is within the allowed limit.
    Check is performed AFTER download as per PRD.
    
    For encrypted PDFs, we skip the page count check here since
    we can't read them without the password. Page count will be
    validated later if needed after decryption.
    
    Args:
        file_path: Path to the downloaded PDF file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        reader = PdfReader(file_path)
        
        # Check if PDF is encrypted
        if reader.is_encrypted:
            # Skip page count check for encrypted PDFs
            # We'll validate after decryption if needed
            logger.info("PDF is encrypted, skipping page count check")
            return True, ""
        
        page_count = len(reader.pages)
        
        if page_count > MAX_PAGES:
            return False, f"100 se zyada pages allowed nahi. Max {MAX_PAGES} pages allowed."
        
        return True, ""
    except Exception as e:
        logger.error(f"Error reading PDF for page count: {e}")
        # If we can't read the PDF, it might be encrypted or corrupted
        # For encrypted PDFs, this is okay - we'll handle it later
        return True, ""  # Allow processing to continue


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password meets requirements.
    
    Args:
        password: Password string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password or password.strip() == "":
        return False, "Password empty nahi ho sakta."
    
    password = password.strip()
    
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password kam se kam {MIN_PASSWORD_LENGTH} characters ka hona chahiye."
    
    if len(password) > MAX_PASSWORD_LENGTH:
        return False, f"Password maximum {MAX_PASSWORD_LENGTH} characters ka ho sakta hai."
    
    return True, ""
