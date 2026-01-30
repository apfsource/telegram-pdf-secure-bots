# 🔐 PDF Password Manager Bot

A Telegram bot for setting, removing, and changing passwords on PDF files using AES-256 encryption.

## Features

- **Set Password**: Add password protection to any PDF
- **Remove Password**: Unlock password-protected PDFs
- **Change Password**: Update existing PDF passwords
- **Direct Upload**: Send PDF without command and choose action
- **Privacy First**: No passwords stored, files deleted immediately

## Setup

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp env.example .env
# Edit .env and add your BOT_TOKEN from @BotFather
```

### 4. Run the Bot

```bash
python bot.py
```

## Commands

| Command   | Description                |
|-----------|----------------------------|
| `/start`  | Welcome + intro + limits   |
| `/help`   | All commands + usage guide |
| `/set`    | Set password on PDF        |
| `/remove` | Remove password from PDF   |
| `/change` | Change PDF password        |

## Limits

- Max file size: **20MB**
- Max pages: **100**
- Password: **6-16 characters**

## Security

- Passwords never stored or logged
- Files deleted immediately after processing
- AES-256 encryption via pikepdf
- One operation per user at a time

## Tech Stack

- Python 3.10+
- python-telegram-bot v20+
- pikepdf (AES-256 encryption)
- PyPDF2 (page counting)
- python-dotenv
