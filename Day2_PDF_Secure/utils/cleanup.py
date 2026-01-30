"""
Cleanup utilities for temporary file management.
Files are deleted immediately after processing for security.
"""

import os
import logging

logger = logging.getLogger(__name__)


def delete_temp_file(file_path: str | None) -> bool:
    """
    Safely delete a temporary file.
    
    Args:
        file_path: Path to the file to delete
        
    Returns:
        True if file was deleted or didn't exist, False on error
    """
    if not file_path:
        return True
    
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Deleted temporary file: {file_path}")
        return True
    except OSError as e:
        logger.error(f"Failed to delete temporary file {file_path}: {e}")
        return False


def delete_multiple_files(*file_paths: str) -> None:
    """
    Delete multiple temporary files.
    
    Args:
        *file_paths: Variable number of file paths to delete
    """
    for file_path in file_paths:
        delete_temp_file(file_path)
