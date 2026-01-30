# Global Rules & Instructions for YOU

---

## 1️⃣ Authority & Scope Rules

```
PRD.md is the SINGLE source of truth.

- Do not assume anything outside PRD.md
- Do not add new features
- Do not remove any requirement
- Do not simplify flows
- Do not change limits, rules, or UX
```

👉 If PRD.md and AI assumptions conflict → **PRD.md always wins**

---

## 2️⃣ Environment & Installation Rules (Very Strict)

```
- No system-level installation is allowed
- Use ONLY Python virtual environment (venv)
- All dependencies must be installable via pip inside venv
- Do NOT use apt, yum, brew, or OS binaries
```

❌ System installs
❌ OS packages
✅ pip + venv only

---

## 3️⃣ Technology Usage Rules

```
- Python 3.10+
- python-telegram-bot v20+
- pikepdf for PDF encryption (AES-256)
- PyPDF2 ONLY for page counting
- python-dotenv for environment variables
```

❌ Replace libraries
❌ Add new frameworks
❌ Ignore versions

---

## 4️⃣ Security Rules (NON-NEGOTIABLE)

```
- Never store passwords (no DB, no logs, no cache)
- Never print or log passwords (even for debugging)
- Delete PDF files immediately after processing
- One PDF per user at a time
- Remove / Change MUST be blocked without old password
- No password guessing or retries
```

⚠️ Any violation = **critical security bug**

---

## 5️⃣ File Validation Rules

```
- Accept ONLY PDF files
- Max file size: 20MB (check BEFORE download)
- Max page count: 100 pages (check AFTER download)
- Reject immediately if any rule fails
```

❌ Partial processing
❌ Silent failure

---

## 6️⃣ UX & Interaction Rules

```
- Commands must work exactly as defined:
  /start /help /set /remove /change

- If user sends PDF without any command:
  Show EXACTLY three inline buttons:
    1) Set Password
    2) Remove Password
    3) Change Password

- Button flows must behave exactly like command flows
- Every rejection must show a clear user-facing message
- No silent exits
```

---

## 7️⃣ State Management Rules

```
- Bot must be fully state-based (per user)
- Track at minimum:
  - current_action
  - current_step
  - temporary_file_path

- State must be RESET on:
  - success
  - failure
  - /start command
  - unexpected exception
```

❌ Global shared state
❌ Mixing data between users

---

## 8️⃣ Error Handling Rules

```
- Use try/except around:
  - File IO
  - PDF open / decrypt
  - Encryption / decryption

- On ANY error:
  - Show user-friendly error message
  - Delete temporary files
  - Reset user state
```

---

## 9️⃣ Code Quality Rules

```
- Code must be modular and production-ready
- Separate handlers, utils, validators
- No monolithic single-file implementation
- No commented-out code
- No TODOs or placeholders
```

---

## 🔟 Output Rules (For AI)

```
- Output FULL runnable code
- No pseudo-code
- No “implement later”
- No placeholders
- Everything must run as-is
```

Run command must be:

```bash
python bot.py
```

inside an activated virtual environment.

---

## 11️⃣ Forbidden Actions (AI MUST NOT DO)

```
- Do not add database
- Do not add authentication system
- Do not add analytics or tracking
- Do not add premium or payment features
- Do not add file history
- Do not add features not defined in PRD.md
```

---

## 12️⃣ Decision Rule (Most Important)

```
If any behavior feels unclear:
- Re-read PRD.md
- Do NOT guess
- Do NOT invent logic
```

---

## ✅ FINAL NOTE

This project is **NOT a demo**.
This is a **real, production-quality Telegram bot**.

Accuracy, security, and adherence to PRD matter more than creativity.
