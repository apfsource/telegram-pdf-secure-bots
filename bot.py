"""
PDF Password Manager Bot - Main Entry Point

A Telegram bot for setting, removing, and changing passwords on PDF files.
Uses AES-256 encryption via pikepdf.

Run: python bot.py (inside activated virtual environment)
"""

import os
import logging
from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Import handlers
from handlers.start import start_command, help_command
from handlers.set_password import get_set_password_handler
from handlers.remove_password import get_remove_password_handler
from handlers.change_password import get_change_password_handler
from handlers.direct_pdf import get_direct_pdf_handler


def main() -> None:
    """
    Main function to initialize and run the bot.
    """
    # Get bot token from environment
    bot_token = os.getenv("BOT_TOKEN")
    
    if not bot_token:
        logger.error("BOT_TOKEN not found in environment variables!")
        logger.error("Please create a .env file with BOT_TOKEN=your_token")
        return
    
    # Create the Application
    application = Application.builder().token(bot_token).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Add conversation handlers for password operations
    # Order matters: command-based handlers should be registered before direct PDF handler
    application.add_handler(get_set_password_handler())
    application.add_handler(get_remove_password_handler())
    application.add_handler(get_change_password_handler())
    
    # Add direct PDF handler (handles PDF sent without command)
    application.add_handler(get_direct_pdf_handler())
    
    # Log startup
    logger.info("PDF Password Manager Bot starting...")
    logger.info("Commands available: /start, /help, /set, /remove, /change")
    
    # Run the bot using polling
    application.run_polling(
        allowed_updates=["message", "callback_query"],
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()
