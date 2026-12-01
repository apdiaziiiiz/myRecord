# 📖 MyRecord — Daily Life & Reflection Journal

**MyRecord** is a personal journaling and reflection web application built with **Django** and **MySQL**. It lets you record daily thoughts, track your moods, attach multimedia memories (photos, audio clips, and videos), organize long-term goals in themed topic notebooks, and protect accounts with email verification and password recovery.

---

## ✨ Features

- 🔐 **User Authentication & Isolation**: Registration, login, logout, and full account deletion—each user only accesses their own entries and topics.
- ✉️ **Email Verification**: New accounts stay inactive (`is_active = False`) until confirmed via a time-limited, single-use verification link.
- 🔑 **Password Recovery**: Self-service "Forgot Password?" flow via email.
- 📅 **Interactive Monthly Calendar**: Browse daily reflections by date and jump across months.
- 🎭 **Mood Tracking & Analytics**: Log daily moods (*Happy, Productive, Excited, Neutral, Tired, Sad, Angry*) and view mood distribution charts.
- ✍️ **Rich-Text Editor & Autosave**: Quill.js editor with background autosaving while writing entries or topics.
- 📸 **Multimedia Attachments**: Attach multiple photos, an audio recording, and a video clip to daily entries and topics.
- 💡 **Topic Notebooks**: Separate long-form notebooks for projects, reading notes, and personal goals.

---

## 🎨 Design Philosophy & Color Palette

MyRecord uses a calm split-screen aesthetic built around three core colors:
- **Forest Green (`#1f3d2b`)**: Sidebars, navigation, card surfaces, and backgrounds.
- **Sand Beige (`#e8dcc4`)**: Warm parchment tone for headings, dates, and accents.
- **Electric Purple (`#8b5cf6`)**: Highlight color for active controls, indicators, and analytics charts.

---

## 📋 Prerequisites

Before installing, make sure you have:
- **Python 3.10+** (tested with Python 3.12)
- **MySQL Server** (running locally or accessible over the network)
- **Git**
- *(Optional)* A **Gmail account with 2-Step Verification** if you want to send real verification/reset emails instead of printing them in the terminal

---

## 🚀 Step-by-Step Setup Guide

Follow these steps in order to set up and run MyRecord locally.

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd myRecord
```

### Step 2: Create & Activate a Virtual Environment

```powershell
# Windows (PowerShell)
python -m venv env
.\env\Scripts\Activate.ps1
```

```bash
# Linux / macOS
python3 -m venv env
source env/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create the MySQL Database

Log in to your MySQL server (via MySQL CLI or MySQL Workbench) and create the database with `utf8mb4` encoding (so emojis and international text work properly):

```sql
CREATE DATABASE IF NOT EXISTS myjournal
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

### Step 5: Configure Environment Variables (`.env`)

Copy the provided template file `.env.example` to `.env` in the project root:

```powershell
# Windows (PowerShell)
Copy-Item .env.example .env
```

```bash
# Linux / macOS
cp .env.example .env
```

Now open `.env` and fill in your own values:

1. **Generate a strong `SECRET_KEY`**:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
   Paste the output into `SECRET_KEY=` in `.env`.

2. **Set Django, Database, and Media values**:
   ```env
   SECRET_KEY=your-generated-secret-key
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost

   DB_NAME=myjournal
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_HOST=127.0.0.1
   DB_PORT=3306

   # Optional: absolute directory for uploaded photos/audio/video.
   # If omitted, defaults to <project-root>/media
   MEDIA_ROOT=C:\myjournal
   ```

3. **Configure Email Delivery** (choose one option):
   - **Option A — Local Development (Console Backend, no Gmail setup needed)**  
     Emails print directly to your terminal:
     ```env
     EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
     ```
   - **Option B — Real Emails via Gmail SMTP**  
     1. Enable **2-Step Verification** in your Google Account security settings.
     2. Go to **Security → 2-Step Verification → App passwords** and generate a 16-character App Password.
     3. Set these values in `.env`:
        ```env
        EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
        EMAIL_HOST=smtp.gmail.com
        EMAIL_PORT=587
        EMAIL_USE_TLS=True
        EMAIL_HOST_USER=your_email@gmail.com
        EMAIL_HOST_PASSWORD=your_16_character_app_password
        DEFAULT_FROM_EMAIL=MyJournal <your_email@gmail.com>
        ```

> **Note:** Never commit `.env` to Git. It is already ignored in `.gitignore`.

### Step 6: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 7: Create an Admin Superuser *(Optional)*

```bash
python manage.py createsuperuser
```

### Step 8: Test SMTP Email Delivery *(Optional)*

If you configured Gmail SMTP in Step 5, verify that emails send cleanly without modifying the database:

```bash
python manage.py send_test_email recipient@example.com
```

### Step 9: Run the Development Server

```bash
python manage.py runserver
```

Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** in your browser.

---

## 🧪 Running Tests

Run the test suite with:

```bash
python manage.py test
```

---

## ⚙️ Architecture & How It Works

### Database Connection (MySQL + PyMySQL)
- Configured in `myRecord/settings.py` under `DATABASES['default']` using `django.db.backends.mysql`.
- `journal/__init__.py` registers `PyMySQL` (`pymysql.install_as_MySQLdb()`) so Django connects cleanly without requiring native C build tools.
- Enforces `utf8mb4` character encoding and `STRICT_TRANS_TABLES` SQL mode for data integrity.

### Media Storage (`MEDIA_ROOT`)
- Configured via the `MEDIA_ROOT` environment variable in `.env` (defaults to `<project-root>/media` if unset).
- Uploaded files are organized by date:
  ```text
  <MEDIA_ROOT>/
  ├── images/YYYY/MM/DD/
  ├── audio/YYYY/MM/DD/
  ├── video/YYYY/MM/DD/
  └── topics/
      ├── images/YYYY/MM/DD/
      ├── audio/YYYY/MM/DD/
      └── video/YYYY/MM/DD/
  ```
- When `DEBUG = True`, Django serves `MEDIA_URL` (`/media/`) directly via `myRecord/urls.py`.

### Authentication & Verification Workflow

```text
┌─────────────────┐       ┌──────────────────────┐       ┌─────────────────────┐
│ 1. User Signs Up├──────►│ 2. Account Created   ├──────►│ 3. Activation Email │
│ (Email + Pass)  │       │    (is_active=False) │       │    Sent via SMTP    │
└─────────────────┘       └──────────────────────┘       └──────────┬──────────┘
                                                                    │ User clicks link
┌─────────────────┐       ┌──────────────────────┐       ┌──────────▼──────────┐
│ 6. Access       │◄──────┤ 5. User Logs In      │◄──────┤ 4. Token Validated  │
│    Dashboard    │       │    (Active User)     │       │    (is_active=True) │
└─────────────────┘       └──────────────────────┘       └─────────────────────┘
```

1. **Registration**: Validates unique username, case-insensitive unique email, and Django's built-in password validators. New users start with `is_active = False`.
2. **Activation Tokens**: `AccountActivationTokenGenerator` (`journal/tokens.py`) generates time-limited tokens (24 hours via `PASSWORD_RESET_TIMEOUT = 86400`) tied to `is_active`, so links automatically become single-use once activated.
3. **Resending Verification**: `/resend-verification/` always displays a generic confirmation message to prevent email enumeration.
4. **Password Reset**: Standard Django token-based recovery flow at `/password-reset/` and `/password-reset-confirm/<uidb64>/<token>/`.

---

## 📂 Project Structure

```text
myRecord/
├── manage.py                                   # Django CLI entry point
├── requirements.txt                            # Python dependencies
├── README.md                                   # Project documentation
├── .env.example                                # Environment variable template
├── .env                                        # Local secrets & config (git-ignored)
├── .gitignore                                  # Git exclusion rules
│
├── myRecord/                                   # Project configuration package
│   ├── __init__.py
│   ├── asgi.py                                 # ASGI entry point
│   ├── settings.py                             # Core Django, MySQL, Media & SMTP settings
│   ├── urls.py                                 # Root URL router
│   └── wsgi.py                                 # WSGI entry point
│
└── journal/                                    # Main journaling application
    ├── __init__.py                             # Registers PyMySQL as MySQLdb
    ├── admin.py                                # Django admin registration
    ├── apps.py
    ├── forms.py                                # Forms (Entry, Topic, Auth, Password Reset)
    ├── models.py                               # JournalEntry, JournalImage, Topic, TopicImage
    ├── tests.py                                # Automated tests for entries, topics & autosave
    ├── tokens.py                               # Custom time-limited activation token generator
    ├── urls.py                                 # App routes (Auth, Dashboard, Entries, Topics)
    ├── views.py                                # Views, analytics, autosave & email handlers
    │
    ├── management/commands/
    │   └── send_test_email.py                  # SMTP diagnostic management command
    │
    ├── templatetags/
    │   └── journal_extras.py                   # Custom template filters
    │
    ├── static/journal/
    │   ├── css/login.css                       # Split-screen auth styling
    │   ├── css/style.css                       # Main dashboard & journal styling
    │   ├── img/nature.jpg                      # Entry/topic header image
    │   └── js/main.js
    │
    └── templates/journal/
        ├── base.html                           # Main layout, sidebar & account deletion modal
        ├── dashboard.html                      # Monthly calendar & mood analytics chart
        ├── auth/                               # Login, signup, verification & reset templates
        ├── emails/                             # HTML & plain-text email templates
        ├── entry/                              # Entry create/edit, detail & delete templates
        └── topic/                              # Topic list, create/edit, detail & delete templates
```

---

## 🔒 Security Notes

- **Secrets Management**: Keep `SECRET_KEY`, database credentials, and Gmail App Passwords strictly in `.env` (never commit `.env`).
- **CSRF & User Isolation**: All state-changing forms and autosave endpoints use CSRF tokens, and entry/topic queries filter by `request.user`.
- **Local Personal Use vs. Public Hosting**: This repository's default settings (`DEBUG=True`, HTTP cookies, direct `MEDIA_URL` serving) are intended for **local development or private single-user use on `127.0.0.1`**. Before deploying to a public server, set `DEBUG=False`, configure HTTPS (`SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`), restrict `ALLOWED_HOSTS`, and serve media through authenticated/protected views rather than open static URLs.
