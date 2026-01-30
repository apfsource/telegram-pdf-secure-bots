"""
Set Password handler - ConversationHandler for /set command flow.
Allows users to set a new password on a PDF file.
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
    WAITING_NEW_PASSWORD,
    ACTION_SET,
    reset_user_state,
    set_user_action,
    set_temp_file_path,
    get_temp_file_path,
    get_original_filename,
)
from utils.validators import is_pdf_file, check_file_size, check_page_count, validate_password
from utils.pdf_utils import set_password, PDFError, WrongPasswordError
from utils.cleanup import delete_temp_file, delete_multiple_files

logger = logging.getLogger(__name__)


async def set_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /set command - start the set password flow.
    """
    # Clean up any existing state
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    reset_user_state(context)
    
    set_user_action(context, ACTION_SET)
    
    await update.message.reply_text(
        "🔐 *Set Password Flow*\n\n"
        "कृपया वह PDF file भेजें जिस पर password लगाना है।\n\n"
        "_Cancel करने के लिए /start भेजें_",
        parse_mode="Markdown"
    )
    return WAITING_PDF


async def receive_pdf_for_set(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive and validate PDF file for setting password.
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
            "अब नया password भेजें (6-16 characters):"
        )
        return WAITING_NEW_PASSWORD
        
    except Exception as e:
        logger.error(f"Error downloading PDF: {e}")
        reset_user_state(context)
        await update.message.reply_text(
            "❌ PDF download करने में error हुई। कृपया दोबारा try करें।"
        )
        return ConversationHandler.END


async def receive_password_for_set(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive password and encrypt the PDF.
    """
    password = update.message.text.strip()
    
    # Validate password
    is_valid, error_msg = validate_password(password)
    if not is_valid:
        await update.message.reply_text(f"❌ {error_msg}\n\nकृपया valid password भेजें (6-16 characters):")
        return WAITING_NEW_PASSWORD
    
    input_path = get_temp_file_path(context)
    original_filename = get_original_filename(context)
    
    if not input_path or not os.path.exists(input_path):
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया /set से दोबारा शुरू करें।"
        )
        return ConversationHandler.END
    
    await update.message.reply_text("🔒 PDF encrypt हो रही है...")
    
    output_path = None
    try:
        # Create output file
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, f"protected_{original_filename}")
        
        # Encrypt the PDF
        set_password(input_path, output_path, password)
        
        # Send the encrypted file
        with open(output_path, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=f"protected_{original_filename}",
                caption="✅ PDF पर password set हो गया!\n\n🔐 अपना password याद रखें।"
            )
        
    except WrongPasswordError as e:
        await update.message.reply_text(f"❌ {str(e)}")
    except PDFError as e:
        await update.message.reply_text(f"❌ {str(e)}")
    except Exception as e:
        logger.error(f"Error encrypting PDF: {e}")
        await update.message.reply_text(
            "❌ PDF encrypt करने में error हुई। कृपया दोबारा try करें।"
        )
    finally:
        # Clean up
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
    
    return ConversationHandler.END


async def cancel_set(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Cancel the set password flow.
    """
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    reset_user_state(context)
    
    await update.message.reply_text(
        "❌ Set password flow cancelled।\n"
        "दोबारा शुरू करने के लिए /set भेजें।"
    )
    return ConversationHandler.END


def get_set_password_handler() -> ConversationHandler:
    """
    Create and return the ConversationHandler for /set command.
    """
    return ConversationHandler(
        entry_points=[CommandHandler("set", set_command)],
        states={
            WAITING_PDF: [
                MessageHandler(filters.Document.ALL, receive_pdf_for_set),
            ],
            WAITING_NEW_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_password_for_set),
            ],
        },
        fallbacks=[CommandHandler("start", cancel_set)],
        allow_reentry=True,
    )
