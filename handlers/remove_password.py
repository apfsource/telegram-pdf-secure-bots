"""
Remove Password handler - ConversationHandler for /remove command flow.
Allows users to remove password from a protected PDF file.
"""

import os
import tempfile
import logging
from telegram import Update
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from utils.state import (
    WAITING_PDF,
    WAITING_OLD_PASSWORD,
    ACTION_REMOVE,
    reset_user_state,
    set_user_action,
    set_temp_file_path,
    get_temp_file_path,
    get_original_filename,
)
from utils.validators import is_pdf_file, check_file_size, check_page_count
from utils.pdf_utils import remove_password, PDFError, WrongPasswordError
from utils.cleanup import delete_temp_file, delete_multiple_files

logger = logging.getLogger(__name__)


async def remove_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /remove command - start the remove password flow.
    """
    # Clean up any existing state
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    reset_user_state(context)
    
    set_user_action(context, ACTION_REMOVE)
    
    await update.message.reply_text(
        "🔓 *Remove Password Flow*\n\n"
        "कृपया वह password protected PDF file भेजें जिससे password हटाना है।\n\n"
        "_Cancel करने के लिए /start भेजें_",
        parse_mode="Markdown"
    )
    return WAITING_PDF


async def receive_pdf_for_remove(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive and validate PDF file for removing password.
    """
    document = update.message.document
    
    # Check if it's a PDF
    if not is_pdf_file(document):
        await update.message.reply_text(
            "❌ Sirf PDF files allowed hain।\n"
            "कृपया valid PDF file भेजें।"
        )
        return WAITING_PDF
    
    # Check file size before download
    is_valid, error_msg = check_file_size(document)
    if not is_valid:
        await update.message.reply_text(f"❌ {error_msg}")
        return WAITING_PDF
    
    await update.message.reply_text("📥 PDF download हो रही है...")
    
    try:
        # Download the file
        file = await document.get_file()
        
        # Create temp file
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, f"pdf_bot_{update.effective_user.id}_{document.file_unique_id}.pdf")
        
        await file.download_to_drive(temp_path)
        
        # Check page count after download
        is_valid, error_msg = check_page_count(temp_path)
        if not is_valid:
            delete_temp_file(temp_path)
            await update.message.reply_text(f"❌ {error_msg}")
            return WAITING_PDF
        
        # Store file path in user data
        set_temp_file_path(context, temp_path, document.file_name)
        
        await update.message.reply_text(
            "✅ PDF received!\n\n"
            "अब PDF का current password भेजें:"
        )
        return WAITING_OLD_PASSWORD
        
    except Exception as e:
        logger.error(f"Error downloading PDF: {e}")
        reset_user_state(context)
        await update.message.reply_text(
            "❌ PDF download करने में error हुई। कृपया दोबारा try करें।"
        )
        return ConversationHandler.END


async def receive_old_password_for_remove(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive old password and decrypt the PDF.
    """
    old_password = update.message.text.strip()
    
    if not old_password:
        await update.message.reply_text("❌ Password empty नहीं हो सकता। कृपया password भेजें:")
        return WAITING_OLD_PASSWORD
    
    input_path = get_temp_file_path(context)
    original_filename = get_original_filename(context)
    
    if not input_path or not os.path.exists(input_path):
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया /remove से दोबारा शुरू करें।"
        )
        return ConversationHandler.END
    
    await update.message.reply_text("🔓 PDF unlock हो रही है...")
    
    output_path = None
    try:
        # Create output file
        temp_dir = tempfile.gettempdir()
        # Remove any 'protected_' prefix if present
        clean_name = original_filename.replace("protected_", "") if original_filename else "unlocked.pdf"
        output_path = os.path.join(temp_dir, f"unlocked_{clean_name}")
        
        # Decrypt the PDF
        remove_password(input_path, output_path, old_password)
        
        # Send the decrypted file
        with open(output_path, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=f"unlocked_{clean_name}",
                caption="✅ PDF से password हट गया!\n\n🔓 अब PDF open है।"
            )
        
    except WrongPasswordError as e:
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
        await update.message.reply_text(f"❌ {str(e)}")
        return ConversationHandler.END
    except PDFError as e:
        await update.message.reply_text(f"❌ {str(e)}")
    except Exception as e:
        logger.error(f"Error decrypting PDF: {e}")
        await update.message.reply_text(
            "❌ PDF unlock करने में error हुई। कृपया दोबारा try करें।"
        )
    finally:
        # Clean up
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
    
    return ConversationHandler.END


async def cancel_remove(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Cancel the remove password flow.
    """
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    reset_user_state(context)
    
    await update.message.reply_text(
        "❌ Remove password flow cancelled।\n"
        "दोबारा शुरू करने के लिए /remove भेजें।"
    )
    return ConversationHandler.END


def get_remove_password_handler() -> ConversationHandler:
    """
    Create and return the ConversationHandler for /remove command.
    """
    return ConversationHandler(
        entry_points=[CommandHandler("remove", remove_command)],
        states={
            WAITING_PDF: [
                MessageHandler(filters.Document.ALL, receive_pdf_for_remove),
            ],
            WAITING_OLD_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_old_password_for_remove),
            ],
        },
        fallbacks=[CommandHandler("start", cancel_remove)],
        allow_reentry=True,
    )
