"""
Central configuration for Login and Signup System.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Holds application-wide constants, database paths, security settings,
lockout policies, validation parameters, and UI design constants.
"""

from pathlib import Path

# =====================================================================
# DIRECTORY AND DATABASE PATHS
# =====================================================================
BASE_DIR: Path = Path(__file__).resolve().parent
DATA_DIR: Path = BASE_DIR / "data"
DB_PATH: Path = DATA_DIR / "app.db"

# Ensure data directory exists
DATA_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================================
# SECURITY & CRYPTOGRAPHY SETTINGS
# =====================================================================
# Standard PBKDF2 with HMAC-SHA256
PBKDF2_ALGORITHM: str = "pbkdf2_sha256"
HASH_NAME: str = "sha256"

# OWASP Recommended Work Factor for PBKDF2-HMAC-SHA256
DEFAULT_PBKDF2_ITERATIONS: int = 600_000

# Bounds for stored iteration validation (defense against DoS or weak hashes)
MIN_PBKDF2_ITERATIONS: int = 10_000
MAX_PBKDF2_ITERATIONS: int = 2_000_000

# Salt and digest lengths
SALT_LENGTH_BYTES: int = 16  # 128-bit cryptographically secure random salt
HASH_LENGTH_BYTES: int = 32  # 256-bit derived digest from SHA-256

# =====================================================================
# APPLICATION-LEVEL RATE LIMITING & LOCKOUT POLICY
# =====================================================================
# NOTE: Account lockout provides application-level protection against repeated
# failed authentication attempts against an account. It does NOT prevent
# credential stuffing generally, offline dictionary cracking if the database
# file is copied, nor does it prevent direct modifications to the SQLite database
# on disk. Additionally, because lockouts are keyed by username, deliberate
# account lockout is possible: an unauthorized party who knows a target username
# could intentionally trigger the threshold and temporarily deny access.
MAX_FAILED_ATTEMPTS: int = 5
LOCKOUT_DURATION_MINUTES: int = 5
LOCKOUT_DURATION_SECONDS: int = 300  # 5 minutes in seconds

# =====================================================================
# USER INPUT CONSTRAINTS
# =====================================================================
MIN_USERNAME_LENGTH: int = 3
MAX_USERNAME_LENGTH: int = 20
MIN_PASSWORD_LENGTH: int = 8

# =====================================================================
# AUDIT & ACTIVITY EVENT TYPES
# =====================================================================
EVENT_LOGIN_SUCCESS: str = "LOGIN_SUCCESS"
EVENT_LOGIN_FAILED: str = "LOGIN_FAILED"
EVENT_ACCOUNT_LOCKED: str = "ACCOUNT_LOCKED"
EVENT_PASSWORD_CHANGED: str = "PASSWORD_CHANGED"

# =====================================================================
# UI VISUAL IDENTITY & THEME PALETTE
# =====================================================================
APP_TITLE: str = "Keystone — Local Identity System"
WINDOW_INITIAL_WIDTH: int = 1120
WINDOW_INITIAL_HEIGHT: int = 760
WINDOW_MIN_WIDTH: int = 760
WINDOW_MIN_HEIGHT: int = 560

COLOR_BG: str = "#F4F5F9"
COLOR_CARD: str = "#FFFFFF"
COLOR_PRIMARY: str = "#5E35B1"
COLOR_PRIMARY_HOVER: str = "#512DA8"
COLOR_PRIMARY_ACTIVE: str = "#4527A0"
COLOR_TEXT_HEADING: str = "#1E1B2E"
COLOR_TEXT_BODY: str = "#334155"
COLOR_TEXT_MUTED: str = "#64748B"
COLOR_BORDER: str = "#E2E8F0"
COLOR_SUCCESS: str = "#16A34A"
COLOR_ERROR: str = "#DC2626"
