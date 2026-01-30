"""
PDF processing utilities using pikepdf for AES-256 encryption.
Handles set, remove, and change password operations.
"""

import logging
import pikepdf

logger = logging.getLogger(__name__)


class PDFError(Exception):
    """Custom exception for PDF processing errors."""
    pass


class WrongPasswordError(PDFError):
    """Raised when the provided password is incorrect."""
    pass


def set_password(input_path: str, output_path: str, password: str) -> None:
    """
    Set a password on a PDF file using AES-256 encryption.
    
    Args:
        input_path: Path to the input PDF file
        output_path: Path for the output encrypted PDF
        password: Password to set on the PDF
        
    Raises:
        PDFError: If encryption fails
    """
    try:
        # Open the PDF (may or may not have a password)
        with pikepdf.open(input_path) as pdf:
            # Save with new password using AES-256 encryption
            pdf.save(
                output_path,
                encryption=pikepdf.Encryption(
                    owner=password,
                    user=password,
                    aes=True,
                    R=6  # AES-256
                )
            )
        logger.info(f"Password set successfully on PDF")
    except pikepdf.PasswordError:
        raise WrongPasswordError("PDF already password protected hai. Pehle password remove karein.")
    except Exception as e:
        logger.error(f"Error setting password: {e}")
        raise PDFError(f"PDF encryption mein error: {str(e)}")


def remove_password(input_path: str, output_path: str, old_password: str) -> None:
    """
    Remove password from a PDF file.
    
    Args:
        input_path: Path to the input encrypted PDF file
        output_path: Path for the output decrypted PDF
        old_password: Current password of the PDF
        
    Raises:
        WrongPasswordError: If the password is incorrect
        PDFError: If decryption fails
    """
    try:
        # Open with password
        with pikepdf.open(input_path, password=old_password) as pdf:
            # Save without encryption
            pdf.save(output_path)
        logger.info(f"Password removed successfully from PDF")
    except pikepdf.PasswordError:
        raise WrongPasswordError("Purana password galat lag raha hai.")
    except Exception as e:
        logger.error(f"Error removing password: {e}")
        raise PDFError(f"PDF decryption mein error: {str(e)}")


def change_password(input_path: str, output_path: str, old_password: str, new_password: str) -> None:
    """
    Change the password of a PDF file.
    
    Args:
        input_path: Path to the input PDF file
        output_path: Path for the output PDF with new password
        old_password: Current password of the PDF
        new_password: New password to set
        
    Raises:
        WrongPasswordError: If the old password is incorrect
        PDFError: If the operation fails
    """
    try:
        # Open with old password
        with pikepdf.open(input_path, password=old_password) as pdf:
            # Save with new password using AES-256 encryption
            pdf.save(
                output_path,
                encryption=pikepdf.Encryption(
                    owner=new_password,
                    user=new_password,
                    aes=True,
                    R=6  # AES-256
                )
            )
        logger.info(f"Password changed successfully on PDF")
    except pikepdf.PasswordError:
        raise WrongPasswordError("Purana password galat lag raha hai.")
    except Exception as e:
        logger.error(f"Error changing password: {e}")
        raise PDFError(f"PDF password change mein error: {str(e)}")


def is_pdf_encrypted(file_path: str) -> bool:
    """
    Check if a PDF file is encrypted.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        True if encrypted, False otherwise
    """
    try:
        with pikepdf.open(file_path) as pdf:
            return False  # Opened without password, not encrypted
    except pikepdf.PasswordError:
        return True  # Needs password, is encrypted
    except Exception:
        return False
