"""
Start and Help command handlers.
Provides welcome message and usage guide.
"""

from telegram import Update
from telegram.ext import ContextTypes

from utils.state import reset_user_state
from utils.cleanup import delete_temp_file


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /start command.
    Shows welcome message with bot introduction and limits.
    Also resets any active user state.
    """
    # Reset user state on /start
    temp_file = context.user_data.get("temp_file_path")
    delete_temp_file(temp_file)
    reset_user_state(context)
    
    welcome_message = """
🔐 *PDF Password Manager Bot* में आपका स्वागत है!

मैं आपकी PDF files पर password set, remove और change करने में मदद करता हूं।

*📋 Commands:*
• /set - PDF पर नया password लगाएं
• /remove - PDF से password हटाएं
• /change - PDF का password बदलें
• /help - सभी commands की जानकारी

*📁 File Limits:*
• Maximum file size: 20MB
• Maximum pages: 100

*🔒 Privacy:*
• आपका password कहीं store नहीं होता
• PDF process होने के बाद तुरंत delete हो जाती है

आप directly PDF भी भेज सकते हैं, मैं आपको options दिखाऊंगा!
"""
    await update.message.reply_text(welcome_message, parse_mode="Markdown")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /help command.
    Shows detailed usage guide for all commands.
    """
    help_message = """
📖 *PDF Password Manager - Help Guide*

*🔐 /set - Password Set करें*
1. /set command भेजें
2. PDF file upload करें
3. नया password भेजें (6-16 characters)
4. Password protected PDF मिल जाएगी

*🔓 /remove - Password Remove करें*
1. /remove command भेजें
2. Password protected PDF upload करें
3. Current password भेजें
4. Unlocked PDF मिल जाएगी

*🔁 /change - Password Change करें*
1. /change command भेजें
2. Password protected PDF upload करें
3. Purana password भेजें
4. Naya password भेजें (6-16 characters)
5. Updated PDF मिल जाएगी

*📁 Direct PDF Upload:*
बिना command के PDF भेजें और options में से choose करें!

*⚠️ Important Notes:*
• Only PDF files allowed
• Max 20MB file size
• Max 100 pages
• Password: 6-16 characters

*🔒 Security:*
आपका data पूरी तरह safe है - कोई password store नहीं होता!
"""
    await update.message.reply_text(help_message, parse_mode="Markdown")
