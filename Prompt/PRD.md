# 📄 PRODUCT REQUIREMENT DOCUMENT (PRD – FINAL)

## Product: Telegram PDF Password Manager Bot

---

## 1️⃣ Product Summary (One-liner)

एक **Telegram bot** जो users को **PDF files पर password set, remove और change** करने की सुविधा देता है —
**secure, privacy-first और mobile-friendly** तरीके से।

---

## 2️⃣ Product Goals

### Primary Goals

* PDF security को **simple और accessible** बनाना
* Non-technical users के लिए **zero-confusion UX**
* Password और files की **100% privacy**

### Secondary Goals

* Fast processing
* Multiple users support
* Clean, maintainable codebase

---

## 3️⃣ Target Users

* Students (notes, assignments, exam PDFs)
* Office / corporate users (salary slips, reports)
* Freelancers
* Mobile-only users
* Non-technical Telegram users

---

## 4️⃣ Platform & Environment

### Platform

* Telegram Bot

### Runtime Environment

* Python 3.10+
* **No system-level installation**
* Only Python **venv** based dependencies

---

## 5️⃣ Tech Stack (Final)

| Layer          | Technology                 |
| -------------- | -------------------------- |
| Language       | Python 3.10+               |
| Bot Framework  | python-telegram-bot (v20+) |
| PDF Encryption | pikepdf (AES-256)          |
| Page Count     | PyPDF2                     |
| Env Management | python-dotenv              |
| Isolation      | Python venv                |

---

## 6️⃣ Core Features (Functional Requirements)

### 6.1 Set Password on PDF

* User PDF पर नया password लगा सकता है
* Encryption: AES-256
* Old password की जरूरत नहीं

### 6.2 Remove Password from PDF

* User PDF से password हटा सकता है
* **Old password mandatory**
* Old password गलत → process stop

### 6.3 Change Password of PDF

* User PDF का password बदल सकता है
* **Old + New password दोनों जरूरी**
* Old password गलत → process stop

---

## 7️⃣ Commands (User Interface)

| Command   | Function                   |
| --------- | -------------------------- |
| `/start`  | Welcome + intro + limits   |
| `/help`   | All commands + usage guide |
| `/set`    | Password set flow start    |
| `/remove` | Password remove flow start |
| `/change` | Password change flow start |

---

## 8️⃣ No-Command PDF Flow (Smart UX)

### Scenario

User **bina koi command likhe** directly PDF bhej deta hai

### Bot Behaviour

* PDF validate karega
* Error नहीं देगा
* User ko **action choose karne ke options** dikhayega

### Buttons Shown

* 🔐 Set Password
* 🔓 Remove Password
* 🔁 Change Password

### Rule

* Remove / Change tabhi possible hai jab **old password user ko pata ho**
* Old password nahi pata → process आगे नहीं बढ़ेगा

---

## 9️⃣ File Validation Rules (Hard Limits)

### 9.1 File Type

* Sirf **PDF**
* Any other format → reject

### 9.2 File Size Limit

* Max: **20 MB**
* File size check **download se pehle**

### 9.3 Page Limit

* Max: **100 pages**
* Page count check **download ke baad**

### Validation Failure Messages

* File too large → “Max file size 20MB allowed”
* Too many pages → “Max 100 pages allowed”

---

## 10️⃣ Password Rules

### New Password

* Minimum length: **6 characters**
* Maximum length: **16 characters**
* Empty password not allowed

### Old Password

* Mandatory for:

  * Remove
  * Change
* Galat password → clear error + stop

---

## 11️⃣ User Flow (Detailed)

### 11.1 Command-Based Flow

1. User command bhejta hai
2. Bot PDF mangta hai
3. File validation hoti hai
4. Password input liya jata hai
5. PDF process hoti hai
6. New PDF user ko bheji jati hai
7. Temporary files delete

### 11.2 No-Command Flow

1. User direct PDF bhejta hai
2. Bot validation karta hai
3. Bot buttons dikhata hai
4. User option select karta hai
5. Same command-based logic follow hota hai

---

## 🔐 12️⃣ Security Requirements (Non-Negotiable)

* Password:

  * Kabhi store, log ya cache nahi hoga
* PDF files:

  * Temporary storage only
  * Process complete hote hi delete
* One PDF at a time per user
* No brute-force attempts
* Remove / Change without old password → strictly blocked

---

## 13️⃣ State Management

Bot har user ke liye ye state maintain karega:

* Current action (`set / remove / change`)
* Current step (`waiting_pdf`, `waiting_old_password`, `waiting_new_password`)
* Temporary file path

### State Reset Conditions

* Process success
* Process failure
* `/start` command
* Timeout / unexpected error

---

## 14️⃣ Error Handling (User-Friendly)

| Situation          | Message                                     |
| ------------------ | ------------------------------------------- |
| Non-PDF file       | “Sirf PDF files allowed hain”               |
| File too large     | “20MB se badi file allowed nahi”            |
| Too many pages     | “100 se zyada pages allowed nahi”           |
| Wrong old password | “Purana password galat lag raha hai”        |
| Flow break         | “Please pehle current step complete karein” |

---

## 15️⃣ Non-Functional Requirements

### Performance

* Fast processing
* Async handling
* Multiple concurrent users

### Reliability

* Bot restart ke baad stale files nahi bachni chahiye

### Maintainability

* Modular code structure
* Clear separation of handlers, utils, validators

---

## 16️⃣ Out of Scope (Current Version)

* PDF merge / split
* Image to PDF
* Password recovery
* Cloud storage
* File history

---

## 17️⃣ Success Metrics

* Users repeat usage karein
* Kam confusion / error messages
* Zero security complaints
* Stable performance under load

---

## 18️⃣ Product Philosophy (Final Note)

यह bot:

* “Jugaad tool” नहीं है
* “Real, privacy-first product” है

Design focus:

* **Security first**
* **User clarity**
* **Simple but powerful UX**

