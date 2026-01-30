"""
State management constants and helpers for the PDF Password Manager Bot.
Per user state tracking for conversation flow.
"""

# Conversation states
WAITING_PDF = 0
WAITING_OLD_PASSWORD = 1
WAITING_NEW_PASSWORD = 2

# Actions
ACTION_SET = "set"
ACTION_REMOVE = "remove"
ACTION_CHANGE = "change"

# User data keys
KEY_ACTION = "current_action"
KEY_FILE_PATH = "temp_file_path"
KEY_ORIGINAL_FILENAME = "original_filename"


def reset_user_state(context) -> None:
    """Reset all user-specific state data."""
    context.user_data.pop(KEY_ACTION, None)
    context.user_data.pop(KEY_FILE_PATH, None)
    context.user_data.pop(KEY_ORIGINAL_FILENAME, None)


def set_user_action(context, action: str) -> None:
    """Set the current action for the user."""
    context.user_data[KEY_ACTION] = action


def get_user_action(context) -> str | None:
    """Get the current action for the user."""
    return context.user_data.get(KEY_ACTION)


def set_temp_file_path(context, file_path: str, original_filename: str) -> None:
    """Store the temporary file path and original filename."""
    context.user_data[KEY_FILE_PATH] = file_path
    context.user_data[KEY_ORIGINAL_FILENAME] = original_filename


def get_temp_file_path(context) -> str | None:
    """Get the stored temporary file path."""
    return context.user_data.get(KEY_FILE_PATH)


def get_original_filename(context) -> str | None:
    """Get the original filename."""
    return context.user_data.get(KEY_ORIGINAL_FILENAME)
