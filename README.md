# Login and Signup System

A clean, reliable desktop authentication and account management system built using Python 3 and Tkinter, featuring local SQLite persistence, PBKDF2-HMAC-SHA256 password hashing, rate-limited account protection, and a modern desktop user interface.

Developed for Course **CSM 216 - Python Project** by **Rounak Prasad**.

---

## 1. Project Overview

The **Login and Signup System** provides a private desktop application for local account registration, credential verification, session management, activity logging, and password administration. Built exclusively with Python standard library components, it requires zero external third-party dependencies.

### Key Highlights
- **Zero Third-Party Dependencies:** Implemented strictly with Python 3 standard library modules (`tkinter`, `sqlite3`, `hashlib`, `secrets`, `hmac`).
- **No Virtual Environment Needed:** Runs directly on standard Python 3.10+ without `pip install` or `.venv`.
- **High-DPI Awareness:** Automatically configures Windows system DPI awareness before GUI initialization for clear fonts and sharp borders.
- **Strict Password Policy & Live Guidance:** Keystroke-level policy checklist feedback and dynamic strength meter (score 0–100).
- **Application-Level Account Protection:** 5-attempt threshold triggers a 5-minute temporary lockout to defend against automated local password guessing.
- **Comprehensive Audit Trail:** Atomic logging of successful logins, failed attempts, lockouts, and credential updates with local timezone presentation.

---

## 2. Main Features

| Feature Area | Implementation Summary |
| :--- | :--- |
| **User Registration** | Case-insensitive uniqueness enforcement (`COLLATE NOCASE`), alphanumeric format validation (3–20 chars), live 5-point password policy checklist, independent password visibility toggles. |
| **Authentication** | Parameterized credential query, PBKDF2 verification, generic failure responses, and dummy password verification for unknown usernames to mitigate timing side-channel enumeration. |
| **Account Protection** | Automatic 5-minute temporary lockout on the 5th consecutive failed login. Real-time remaining lockout countdown displayed on subsequent attempts. |
| **Session & Navigation** | In-memory session state management (`App.session`) excluding sensitive cryptographic secrets. Navigation guard protecting internal screens from unauthenticated access. |
| **Dashboard** | Displays genuine account statistics: username, membership timestamp, previous login timestamp, account status, recorded failed attempts, and most recent security event. |
| **Activity Audit Trail** | Tabular display of security events (`LOGIN_SUCCESS`, `LOGIN_FAILED`, `ACCOUNT_LOCKED`, `PASSWORD_CHANGED`) rendered in the user's local timezone. |
| **Account Settings** | Authenticated password update workflow requiring current password verification, full policy validation on the new secret, and real-time match confirmation. |

---

## 3. Project Structure

```text
login_and_signup/
│
├── main.py               # Application entry point and Windows DPI setup
├── config.py             # Paths, account policy, and global configuration
├── database.py           # SQLite schema and connection lifecycle
├── security.py           # PBKDF2 hashing and digest verification
├── validators.py         # Username and password validation / strength scoring
├── auth_service.py       # Registration, authentication, lockout, profile, password change
├── activity_service.py   # Security-event recording and local-time presentation
│
├── ui/                   # Desktop User Interface (Tkinter)
│   ├── app.py            # Main window, session state, and screen router
│   ├── theme.py          # Palette, typography, and ttk theme
│   ├── components.py     # Reusable cards, inputs, navigation, and layout helpers
│   └── screens/          # The 5 application screens
│       ├── login.py      # Sign-in screen
│       ├── signup.py     # Account creation screen
│       ├── dashboard.py  # Overview screen
│       ├── activity.py   # Audit log screen
│       └── settings.py   # Password change & preferences screen
│
├── tests/
│   ├── __init__.py
│   └── test_auth_services.py  # Core authentication and lockout service tests
│
├── data/                 # Local SQLite database directory (runtime)
│   ├── .gitkeep
│   └── app.db            # SQLite database file (created automatically)
│
├── requirements.txt      # Python standard library module notes
└── README.md             # Project documentation and instructions
```

---

## 4. How to Run the Application

You do not need to create or activate any virtual environment. Simply run:

### Windows (PowerShell or Command Prompt):
```powershell
python main.py
```
*(or `py main.py`)*

### macOS / Linux:
```bash
python3 main.py
```

The application will automatically initialize the database at `data/app.db` on first run and display the Sign-in window.

---

## 5. Running the Tests

To verify the core business logic (registration, duplicate checks, failed attempt tracking, lockout, and password changes):

```powershell
python -m unittest discover -s tests -v
```

---

## 6. How to Reset Application Data

If you want to clear all accounts and start fresh:
1. Close the application.
2. Delete the database file:
   ```powershell
   Remove-Item data\app.db -Force
   ```
3. Re-launch with `python main.py`. A clean database is automatically created.
