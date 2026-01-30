"""
Change Password handler - ConversationHandler for /change command flow.
Allows users to change password on a protected PDF file.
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
    WAITING_NEW_PASSWORD,
    ACTION_CHANGE,
    reset_user_state,
    set_user_action,
    set_temp_file_path,
    get_temp_file_path,
    get_original_filename,
)
from utils.validators import is_pdf_file, check_file_size, check_page_count, validate_password
from utils.pdf_utils import change_password, PDFError, WrongPasswordError
from utils.cleanup import delete_temp_file, delete_multiple_files

logger = logging.getLogger(__name__)

# Additional state for storing old password temporarily in memory
KEY_OLD_PASSWORD = "_old_password_temp"


async def change_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /change command - start the change password flow.
    """
    # Clean up any existing state
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    reset_user_state(context)
    context.user_data.pop(KEY_OLD_PASSWORD, None)
    
    set_user_action(context, ACTION_CHANGE)
    
    await update.message.reply_text(
        "🔁 *Change Password Flow*\n\n"
        "कृपया वह password protected PDF file भेजें जिसका password बदलना है।\n\n"
        "_Cancel करने के लिए /start भेजें_",
        parse_mode="Markdown"
    )
    return WAITING_PDF


async def receive_pdf_for_change(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive and validate PDF file for changing password.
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
            "अब PDF का *purana (current) password* भेजें:",
            parse_mode="Markdown"
        )
        return WAITING_OLD_PASSWORD
        
    except Exception as e:
        logger.error(f"Error downloading PDF: {e}")
        reset_user_state(context)
        await update.message.reply_text(
            "❌ PDF download करने में error हुई। कृपया दोबारा try करें।"
        )
        return ConversationHandler.END


async def receive_old_password_for_change(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive old password and proceed to ask for new password.
    """
    old_password = update.message.text.strip()
    
    if not old_password:
        await update.message.reply_text("❌ Password empty नहीं हो सकता। कृपया purana password भेजें:")
        return WAITING_OLD_PASSWORD
    
    # Store old password temporarily in memory (will be cleared after use)
    context.user_data[KEY_OLD_PASSWORD] = old_password
    
    await update.message.reply_text(
        "✅ Purana password received!\n\n"
        "अब *naya password* भेजें (6-16 characters):",
        parse_mode="Markdown"
    )
    return WAITING_NEW_PASSWORD


async def receive_new_password_for_change(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Receive new password and change the PDF password.
    """
    new_password = update.message.text.strip()
    
    # Validate new password
    is_valid, error_msg = validate_password(new_password)
    if not is_valid:
        await update.message.reply_text(f"❌ {error_msg}\n\nकृपया valid password भेजें (6-16 characters):")
        return WAITING_NEW_PASSWORD
    
    input_path = get_temp_file_path(context)
    original_filename = get_original_filename(context)
    old_password = context.user_data.get(KEY_OLD_PASSWORD)
    
    if not input_path or not os.path.exists(input_path) or not old_password:
        context.user_data.pop(KEY_OLD_PASSWORD, None)
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया /change से दोबारा शुरू करें।"
        )
        return ConversationHandler.END
    
    await update.message.reply_text("🔁 PDF password change हो रहा है...")
    
    output_path = None
    try:
        # Create output file
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, f"updated_{original_filename}")
        
        # Change the PDF password
        change_password(input_path, output_path, old_password, new_password)
        
        # Send the updated file
        with open(output_path, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=f"updated_{original_filename}",
                caption="✅ PDF का password बदल गया!\n\n🔐 अपना नया password याद रखें।"
            )
        
    except WrongPasswordError as e:
        context.user_data.pop(KEY_OLD_PASSWORD, None)
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
        await update.message.reply_text(f"❌ {str(e)}")
        return ConversationHandler.END
    except PDFError as e:
        await update.message.reply_text(f"❌ {str(e)}")
    except Exception as e:
        logger.error(f"Error changing PDF password: {e}")
        await update.message.reply_text(
            "❌ PDF password change करने में error हुई। कृपया दोबारा try करें।"
        )
    finally:
        # Clean up - including old password from memory
        context.user_data.pop(KEY_OLD_PASSWORD, None)
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
    
    return ConversationHandler.END


async def cancel_change(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Cancel the change password flow.
    """
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    context.user_data.pop(KEY_OLD_PASSWORD, None)
    reset_user_state(context)
    
    await update.message.reply_text(
        "❌ Change password flow cancelled।\n"
        "दोबारा शुरू करने के लिए /change भेजें।"
    )
    return ConversationHandler.END


def get_change_password_handler() -> ConversationHandler:
    """
    Create and return the ConversationHandler for /change command.
    """
    return ConversationHandler(
        entry_points=[CommandHandler("change", change_command)],
        states={
            WAITING_PDF: [
                MessageHandler(filters.Document.ALL, receive_pdf_for_change),
            ],
            WAITING_OLD_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_old_password_for_change),
            ],
            WAITING_NEW_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_new_password_for_change),
            ],
        },
        fallbacks=[CommandHandler("start", cancel_change)],
        allow_reentry=True,
    )
