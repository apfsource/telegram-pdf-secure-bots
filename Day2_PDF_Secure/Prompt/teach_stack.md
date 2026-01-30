# 🧱 TECH STACK (FINAL & PRODUCTION-READY)

## 1️⃣ Platform

* **Telegram Bot API**
* Polling mode (simple, VPS-friendly)

---

## 2️⃣ Language

### ✅ Python 3.10+

क्यों?

* Stable
* PDF libraries mature
* Telegram bot ecosystem strong
* VPS pe easily available

> ⚠️ Python ke alawa **koi system package install nahi** karenge

---

## 3️⃣ Bot Framework

### ✅ `python-telegram-bot` (v20+)

**Why best?**

* Async (fast)
* Clean handler system
* user_data / context built-in
* Buttons, callbacks sab smooth

📦 Install (venv ke andar):

```bash
pip install python-telegram-bot==20.*
```

---

## 4️⃣ PDF Processing Engine (Most Important)

### ✅ `pikepdf`

**Reason (clear decision):**

* AES-256 encryption
* Fast
* Industry-grade
* PyPDF2 se zyada reliable

📦 Install:

```bash
pip install pikepdf
```

💡 Note:
`pikepdf` apne saath required binaries **wheel ke through** laata hai
→ system pe extra install ki zarurat nahi

---

## 5️⃣ Page Count Check (Lightweight)

### ✅ `PyPDF2`

Use sirf:

* Page count nikalne ke liye

📦 Install:

```bash
pip install PyPDF2
```

(Heavy kaam pikepdf karega, PyPDF2 sirf read)

---

## 6️⃣ Environment Management

### ✅ `venv` (Python built-in)

### Folder Structure

```
pdf-bot/
│
├── venv/
├── bot.py
├── handlers/
│   ├── start.py
│   ├── set.py
│   ├── remove.py
│   └── change.py
├── utils/
│   ├── pdf_utils.py
│   ├── validators.py
│   └── cleanup.py
├── .env
└── requirements.txt
```

---

## 7️⃣ venv Setup (Step-by-Step)

### 1️⃣ venv create

```bash
python3 -m venv venv
```

### 2️⃣ Activate venv

```bash
source venv/bin/activate
```

(Windows me: `venv\Scripts\activate`)

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

## 8️⃣ `requirements.txt` (Final)

```txt
python-telegram-bot==20.*
pikepdf
PyPDF2
python-dotenv
```

---

## 9️⃣ Environment Variables (Security Rule)

### `.env` file

```env
BOT_TOKEN=xxxxxxxxxxxxxxxx
MAX_FILE_SIZE=20971520
MAX_PAGES=100
```

### Load in code

```python
from dotenv import load_dotenv
import os

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
```

❌ Token kabhi code me hard-code nahi

---

## 🔐 10️⃣ Security & Isolation (Why this stack is best)

| Concern             | Solution           |
| ------------------- | ------------------ |
| System pollution    | ❌ None (venv only) |
| Dependency conflict | ❌ None             |
| Easy deploy         | ✅ Yes              |
| VPS portability     | ✅ Any Linux        |
| Rollback            | ✅ venv delete      |

