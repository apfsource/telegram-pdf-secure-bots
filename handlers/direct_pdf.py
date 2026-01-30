"""
Direct PDF handler - Handles PDF files sent without any command.
Shows inline buttons for user to choose action: Set, Remove, or Change password.
"""

import os
import tempfile
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from utils.state import (
    WAITING_OLD_PASSWORD,
    WAITING_NEW_PASSWORD,
    ACTION_SET,
    ACTION_REMOVE,
    ACTION_CHANGE,
    reset_user_state,
    set_user_action,
    set_temp_file_path,
    get_temp_file_path,
    get_original_filename,
    get_user_action,
)
from utils.validators import is_pdf_file, check_file_size, check_page_count, validate_password
from utils.pdf_utils import set_password, remove_password, change_password, PDFError, WrongPasswordError
from utils.cleanup import delete_temp_file, delete_multiple_files

logger = logging.getLogger(__name__)

# States for direct PDF conversation
WAITING_ACTION = 10
DIRECT_WAITING_OLD_PASSWORD = 11
DIRECT_WAITING_NEW_PASSWORD = 12

# Callback data
CALLBACK_SET = "direct_set"
CALLBACK_REMOVE = "direct_remove"
CALLBACK_CHANGE = "direct_change"

# Key for storing old password in change flow
KEY_OLD_PASSWORD = "_old_password_temp"


async def handle_direct_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle PDF file sent without any command.
    Validate and show action buttons.
    """
    document = update.message.document
    
    # Check if it's a PDF
    if not is_pdf_file(document):
        await update.message.reply_text(
            "❌ Sirf PDF files allowed hain।\n"
            "कृपया valid PDF file भेजें या /help देखें।"
        )
        return ConversationHandler.END
    
    # Check file size before download
    is_valid, error_msg = check_file_size(document)
    if not is_valid:
        await update.message.reply_text(f"❌ {error_msg}")
        return ConversationHandler.END
    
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
            return ConversationHandler.END
        
        # Store file path in user data
        set_temp_file_path(context, temp_path, document.file_name)
        
        # Show action buttons
        keyboard = [
            [InlineKeyboardButton("🔐 Set Password", callback_data=CALLBACK_SET)],
            [InlineKeyboardButton("🔓 Remove Password", callback_data=CALLBACK_REMOVE)],
            [InlineKeyboardButton("🔁 Change Password", callback_data=CALLBACK_CHANGE)],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "✅ PDF received!\n\n"
            "आप क्या करना चाहते हैं?",
            reply_markup=reply_markup
        )
        return WAITING_ACTION
        
    except Exception as e:
        logger.error(f"Error downloading PDF: {e}")
        reset_user_state(context)
        await update.message.reply_text(
            "❌ PDF download करने में error हुई। कृपया दोबारा try करें।"
        )
        return ConversationHandler.END


async def handle_action_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle button click for action selection.
    """
    query = update.callback_query
    await query.answer()
    
    action = query.data
    
    if action == CALLBACK_SET:
        set_user_action(context, ACTION_SET)
        await query.edit_message_text(
            "🔐 *Set Password*\n\n"
            "अब नया password भेजें (6-16 characters):",
            parse_mode="Markdown"
        )
        return DIRECT_WAITING_NEW_PASSWORD
    
    elif action == CALLBACK_REMOVE:
        set_user_action(context, ACTION_REMOVE)
        await query.edit_message_text(
            "🔓 *Remove Password*\n\n"
            "अब PDF का current password भेजें:",
            parse_mode="Markdown"
        )
        return DIRECT_WAITING_OLD_PASSWORD
    
    elif action == CALLBACK_CHANGE:
        set_user_action(context, ACTION_CHANGE)
        await query.edit_message_text(
            "🔁 *Change Password*\n\n"
            "अब PDF का *purana (current) password* भेजें:",
            parse_mode="Markdown"
        )
        return DIRECT_WAITING_OLD_PASSWORD
    
    return ConversationHandler.END


async def handle_password_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle password input for set action (direct flow).
    """
    password = update.message.text.strip()
    action = get_user_action(context)
    
    if action == ACTION_SET:
        # Validate password
        is_valid, error_msg = validate_password(password)
        if not is_valid:
            await update.message.reply_text(f"❌ {error_msg}\n\nकृपया valid password भेजें (6-16 characters):")
            return DIRECT_WAITING_NEW_PASSWORD
        
        return await process_set_password(update, context, password)
    
    return ConversationHandler.END


async def handle_old_password_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle old password input for remove/change actions.
    """
    old_password = update.message.text.strip()
    action = get_user_action(context)
    
    if not old_password:
        await update.message.reply_text("❌ Password empty नहीं हो सकता। कृपया password भेजें:")
        return DIRECT_WAITING_OLD_PASSWORD
    
    if action == ACTION_REMOVE:
        return await process_remove_password(update, context, old_password)
    
    elif action == ACTION_CHANGE:
        # Store old password and ask for new one
        context.user_data[KEY_OLD_PASSWORD] = old_password
        await update.message.reply_text(
            "✅ Purana password received!\n\n"
            "अब *naya password* भेजें (6-16 characters):",
            parse_mode="Markdown"
        )
        return DIRECT_WAITING_NEW_PASSWORD
    
    return ConversationHandler.END


async def handle_new_password_for_change(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle new password input for change action.
    """
    new_password = update.message.text.strip()
    action = get_user_action(context)
    
    # Check if this is for SET or CHANGE
    if action == ACTION_SET:
        return await handle_password_input(update, context)
    
    # Validate new password
    is_valid, error_msg = validate_password(new_password)
    if not is_valid:
        await update.message.reply_text(f"❌ {error_msg}\n\nकृपया valid password भेजें (6-16 characters):")
        return DIRECT_WAITING_NEW_PASSWORD
    
    old_password = context.user_data.get(KEY_OLD_PASSWORD)
    if not old_password:
        context.user_data.pop(KEY_OLD_PASSWORD, None)
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया PDF दोबारा भेजें।"
        )
        return ConversationHandler.END
    
    return await process_change_password(update, context, old_password, new_password)


async def process_set_password(update: Update, context: ContextTypes.DEFAULT_TYPE, password: str) -> int:
    """
    Process setting password on PDF.
    """
    input_path = get_temp_file_path(context)
    original_filename = get_original_filename(context)
    
    if not input_path or not os.path.exists(input_path):
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया PDF दोबारा भेजें।"
        )
        return ConversationHandler.END
    
    await update.message.reply_text("🔒 PDF encrypt हो रही है...")
    
    output_path = None
    try:
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, f"protected_{original_filename}")
        
        set_password(input_path, output_path, password)
        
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
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
    
    return ConversationHandler.END


async def process_remove_password(update: Update, context: ContextTypes.DEFAULT_TYPE, old_password: str) -> int:
    """
    Process removing password from PDF.
    """
    input_path = get_temp_file_path(context)
    original_filename = get_original_filename(context)
    
    if not input_path or not os.path.exists(input_path):
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया PDF दोबारा भेजें।"
        )
        return ConversationHandler.END
    
    await update.message.reply_text("🔓 PDF unlock हो रही है...")
    
    output_path = None
    try:
        temp_dir = tempfile.gettempdir()
        clean_name = original_filename.replace("protected_", "") if original_filename else "unlocked.pdf"
        output_path = os.path.join(temp_dir, f"unlocked_{clean_name}")
        
        remove_password(input_path, output_path, old_password)
        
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
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
    
    return ConversationHandler.END


async def process_change_password(update: Update, context: ContextTypes.DEFAULT_TYPE, old_password: str, new_password: str) -> int:
    """
    Process changing password on PDF.
    """
    input_path = get_temp_file_path(context)
    original_filename = get_original_filename(context)
    
    if not input_path or not os.path.exists(input_path):
        context.user_data.pop(KEY_OLD_PASSWORD, None)
        reset_user_state(context)
        await update.message.reply_text(
            "❌ Session expired। कृपया PDF दोबारा भेजें।"
        )
        return ConversationHandler.END
    
    await update.message.reply_text("🔁 PDF password change हो रहा है...")
    
    output_path = None
    try:
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, f"updated_{original_filename}")
        
        change_password(input_path, output_path, old_password, new_password)
        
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
        context.user_data.pop(KEY_OLD_PASSWORD, None)
        delete_multiple_files(input_path, output_path)
        reset_user_state(context)
    
    return ConversationHandler.END


async def cancel_direct(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Cancel the direct PDF flow.
    """
    temp_file = get_temp_file_path(context)
    delete_temp_file(temp_file)
    context.user_data.pop(KEY_OLD_PASSWORD, None)
    reset_user_state(context)
    
    await update.message.reply_text(
        "❌ Flow cancelled।\n"
        "PDF दोबारा भेजें या commands use करें।"
    )
    return ConversationHandler.END


def get_direct_pdf_handler() -> ConversationHandler:
    """
    Create and return the ConversationHandler for direct PDF uploads.
    """
    return ConversationHandler(
        entry_points=[
            MessageHandler(filters.Document.ALL & ~filters.COMMAND, handle_direct_pdf),
        ],
        states={
            WAITING_ACTION: [
                CallbackQueryHandler(handle_action_callback),
            ],
            DIRECT_WAITING_OLD_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_old_password_input),
            ],
            DIRECT_WAITING_NEW_PASSWORD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_new_password_for_change),
            ],
        },
        fallbacks=[CommandHandler("start", cancel_direct)],
        allow_reentry=True,
    )


# Import CommandHandler for fallbacks
from telegram.ext import CommandHandler
