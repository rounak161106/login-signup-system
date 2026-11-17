# Login and Signup System

A clean, reliable desktop authentication and account management system built using Python 3 and Tkinter, featuring local SQLite persistence, PBKDF2-HMAC-SHA256 password hashing, rate-limited account protection, and an Editorial / Swiss-inspired user interface.

Developed for Course **CSM 216 - Python Project** by **Rounak Prasad**.

---

## 1. Project Overview

The **Login and Signup System** provides a private desktop application for local account registration, secure credential verification, session management, activity logging, and password administration. Built exclusively with Python standard library components, it requires zero external third-party dependencies while implementing robust defense-in-depth security principles.

### Key Highlights
- **Zero Third-Party Dependencies:** Implemented strictly with Python 3 standard library modules (`tkinter`, `sqlite3`, `hashlib`, `secrets`, `hmac`).
- **High-DPI Awareness:** Automatically configures Windows system DPI awareness before GUI initialization for razor-sharp typography and hairline borders.
- **Editorial Design Direction:** Clean asymmetric split-screen layout, restrained slate-indigo palette, optical typography hierarchy, and subtle micro-feedback.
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

## 3. Technologies Used

- **Python 3.10+** (tested on Python 3.13)
- **Tkinter & `ttk`**: Standard desktop graphical interface and native themed widgets.
- **SQLite 3**: Embedded relational database engine with foreign key enforcement (`PRAGMA foreign_keys = ON;`).
- **`hashlib`**: PBKDF2-HMAC-SHA256 key derivation with 600,000 iterations.
- **`secrets`**: Cryptographically secure random 16-byte salt generation.
- **`hmac`**: `hmac.compare_digest` to avoid content-dependent early exits during digest comparison.
- **`unittest`**: Comprehensive automated test suite (100 tests) with isolated temporary SQLite fixtures.

---

## 4. Directory Structure

```text
login_and_signup/
│
├── config.py                 # Central configuration (security parameters, UI colors, fonts)
├── database.py               # SQLite connection context manager & schema initialization
├── security.py               # PBKDF2 password hashing & safe digest comparison
├── validators.py             # Username format, password policy, & strength calculation
├── auth_service.py           # Core business logic (registration, login, lockout, profile)
├── activity_service.py       # Activity event logging and timestamp formatting
├── main.py                   # Desktop application entry point & High-DPI setup
├── requirements.txt          # Standard library module documentation
├── .gitignore                # Clean exclusion of .venv, databases, caches, screenshots
├── README.md                 # Project overview and execution guide
│
├── docs/
│   ├── USER_GUIDE.md         # End-to-end user manual and workflow instructions
│   ├── SECURITY.md           # Detailed security design, threat model, and limitations
│   ├── UI_UX_DESIGN_BRIEF.md # Approved visual specifications and design rules
│   └── UI_AUDIT.md           # Forensic UI audit and responsive layout benchmarks
│
├── tests/
│   ├── __init__.py           # Test package initialization
│   ├── test_database.py      # Database initialization, schemas, and foreign keys (5 tests)
│   ├── test_security.py      # PBKDF2 hashing, salt uniqueness, malformed records (19 tests)
│   ├── test_validators.py    # Username rules, password checklist, strength meter (22 tests)
│   ├── test_auth.py          # Registration, login, lockout, dummy timing defense (28 tests)
│   ├── test_activity.py      # Event logging, ordering, local timezone rendering (4 tests)
│   └── test_ui.py            # Tkinter forms, screen routing, session guards, widgets (22 tests)
│
└── data/                     # Local SQLite database storage (excluded from git)
    └── app.db                # Runtime SQLite database file
```

---

## 5. Requirements & Installation

### Prerequisites
- Python 3.10, 3.11, 3.12, or 3.13 installed with Tkinter support (standard in official python.org Windows installers).
- No external packages are required.

### Setup Instructions

1. **Clone or Extract the Project:**
   ```powershell
   cd d:\login_and_signup
   ```

2. **Create and Activate Virtual Environment (Recommended):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. **Verify Dependencies:**
   All required packages are part of the Python standard library. Verify by running:
   ```powershell
   python -m compileall .
   ```

---

## 6. Launching the Application

Start the desktop application using the virtual environment interpreter:

```powershell
.venv\Scripts\python.exe main.py
```

*Note: On launch, the database schema is automatically verified and initialized at `data/app.db` if it does not already exist.*

---

## 7. Running the Automated Tests

The project includes 100 comprehensive unit and integration tests covering database operations, cryptographic functions, input validators, authentication workflows, activity auditing, and Tkinter UI components.

Run the entire test suite using `unittest` discovery:

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Expected output:
```text
Ran 100 tests in ~8.2s
OK
```

---

## 8. Data Storage & Resetting Application Data

### Data Location
Application data is stored locally in an embedded SQLite database:
- `data/app.db`

### Resetting Data Safely
To completely wipe local test data and start with a fresh database:
1. Ensure the application is closed.
2. Delete the `data/app.db` file (or the entire `data/` folder):
   ```powershell
   Remove-Item -Path data\app.db -Force
   ```
3. Re-launch `main.py` or run `init_database()`. The application will automatically recreate the database tables cleanly.

---

## 9. Security Design & Threat Model Summary

- **Password Storage:** Plaintext passwords are never persisted. Passwords are transformed using PBKDF2-HMAC-SHA256 with 600,000 iterations and a unique 16-byte cryptographically secure random salt generated via `secrets.token_bytes()`.
- **Digest Verification:** Verification uses `hmac.compare_digest` on derived and stored digests to avoid content-dependent early exits during comparison.
- **Timing Enumeration Mitigation:** When an unknown username is supplied during authentication, a precomputed dummy PBKDF2 hash using production parameters is verified before returning, reducing execution-time disparities that could otherwise reveal account existence.
- **Application-Level Lockout:** Accounts are temporarily locked for 5 minutes after 5 consecutive failed login attempts, rate-limiting interactive guessing attempts on the running application.
- **Session Isolation:** The in-memory session object (`App.session`) stores only non-sensitive account profile metadata (`user_id`, `username`, `created_at`, `previous_login_at`, `is_active`) and never contains plaintext passwords, salts, or stored password hashes.

For detailed security mechanics, consult [docs/SECURITY.md](file:///d:/login_and_signup/docs/SECURITY.md).

---

## 10. Known Architectural Limitations

As a private single-node desktop application, the system operates within standard operating system and language boundaries:
1. **Unencrypted SQLite Storage:** The SQLite database file on disk is not encrypted at rest. Users requiring file-level encryption should utilize OS-level disk encryption (such as BitLocker).
2. **Offline Attack Scope:** Application-level account lockout prevents online brute-force guessing against the running GUI, but does not prevent an attacker with raw file access from attempting offline dictionary attacks against copied password hashes.
3. **Deliberate Lockout (Denial of Service):** Because lockout is tracked per account username, an unauthorized party who knows a target username could deliberately enter incorrect credentials to trigger temporary lockout for that user.
4. **CPython String Immutability:** When password entry fields are cleared, GUI widgets and local variable references are released; however, standard CPython immutable `str` objects cannot be forcibly zeroized in memory buffers.

---

## 11. User Documentation

For step-by-step user instructions with screenshots and workflow guidelines, consult:
- [docs/USER_GUIDE.md](file:///d:/login_and_signup/docs/USER_GUIDE.md) — Step-by-step application walkthrough.
- [docs/SECURITY.md](file:///d:/login_and_signup/docs/SECURITY.md) — Cryptographic architecture and threat analysis.
- [docs/UI_UX_DESIGN_BRIEF.md](file:///d:/login_and_signup/docs/UI_UX_DESIGN_BRIEF.md) — Visual styling and layout specifications.
