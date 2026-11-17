"""
Authentication and User Account Business Logic.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Phase 4: Complete Authentication, Session Management, Account Protection,
and Account Operations.

Provides:
- register_user: User registration coordination with input validation and PBKDF2 hashing.
- authenticate_user: Credential verification, application-level lockout protection,
  activity auditing, and previous login capture.
- change_password: Authenticated password updates with current credential verification,
  policy validation, and security event logging.
- get_user_profile: Read-only profile details retrieval without sensitive secrets.
"""

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union
import config
from activity_service import (
    EVENT_ACCOUNT_LOCKED,
    EVENT_LOGIN_FAILED,
    EVENT_LOGIN_SUCCESS,
    EVENT_PASSWORD_CHANGED,
    record_activity,
)
from database import get_db_connection
from security import hash_password, verify_password
from validators import validate_password, validate_username

# Precomputed dummy PBKDF2-HMAC-SHA256 record using production parameters (600,000 iterations).
# Used to mitigate username enumeration side-channels by performing a dummy verification
# when an unknown username is supplied, rather than returning immediately.
DUMMY_PASSWORD_HASH: str = (
    "pbkdf2_sha256$600000$cdb3d70518497681e91d0c10d5df98dc$7ec84ff7a90371e509a2a4e81f8be0ca7200ad1193652e47dcf7d45303f152d2"
)


def register_user(
    username: str,
    password: str,
    confirm_password: str,
    db_path: Optional[Union[str, Path]] = None,
    iterations: Optional[int] = None,
) -> Tuple[bool, str]:
    """
    Registers a new user account end-to-end.

    Steps:
    1. Validates username length and character policy.
    2. Validates password complexity policy.
    3. Confirms that password and confirm_password match exactly.
    4. Performs duplicate username check in the database.
    5. Hashes the password using PBKDF2-HMAC-SHA256 with a unique salt.
    6. Persists the new user atomically into SQLite.
    7. Catches integrity constraints to safely handle duplicate race conditions.

    Returns:
    - (True, "Account created successfully.") on success.
    - (False, error_message) on any validation or database failure.
    """
    if db_path is None:
        db_path = config.DB_PATH

    # 1. Validate Username
    user_valid, user_error = validate_username(username)
    if not user_valid:
        return False, user_error

    # 2. Validate Password Policy
    pass_valid, missing_rules = validate_password(password)
    if not pass_valid:
        formatted_rules = "\n• ".join(missing_rules)
        return False, f"Password requirements not met:\n• {formatted_rules}"

    # 3. Confirm Password Match
    if password != confirm_password:
        return False, "Passwords do not match. Please re-enter."

    # 4. Connect to database and verify username availability
    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()

            # Pre-check for duplicate username (case-insensitive due to COLLATE NOCASE)
            cursor.execute(
                "SELECT id FROM users WHERE username = ?;",
                (username,),
            )
            existing_user = cursor.fetchone()
            if existing_user is not None:
                return False, "Username is already taken. Please choose another."

            # 5. Generate secure PBKDF2-HMAC-SHA256 password hash
            if iterations is not None:
                password_hash = hash_password(password, iterations=iterations)
            else:
                password_hash = hash_password(password)

            # 6. Capture current UTC timestamp
            created_at = datetime.now(timezone.utc).isoformat()

            # 7. Atomic user insertion
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, created_at, failed_attempts, is_active)
                VALUES (?, ?, ?, 0, 1);
                """,
                (username, password_hash, created_at),
            )

        return True, "Account created successfully. Please log in."

    except sqlite3.IntegrityError:
        # Gracefully handle database uniqueness constraint violations
        return False, "Username is already taken. Please choose another."
    except Exception as ex:
        return False, f"An unexpected database error occurred: {str(ex)}"


def authenticate_user(
    username: str,
    password: str,
    db_path: Optional[Union[str, Path]] = None,
    current_time: Optional[datetime] = None,
    dummy_hash: Optional[str] = None,
) -> Tuple[bool, str, Optional[Dict[str, Any]], Optional[str]]:
    """
    Authenticates a user against SQLite storage with application-level protection
    against repeated failed authentication attempts via temporary account lockout.

    Returns:
    (success: bool, message: str, user_data: Optional[dict], failure_reason: Optional[str])

    Failure reasons:
    - 'EMPTY_FIELDS': Username or password missing.
    - 'INVALID_CREDENTIALS': User not found or incorrect password.
    - 'ACCOUNT_INACTIVE': Account is disabled (is_active != 1).
    - 'ACCOUNT_LOCKED': Account currently locked due to too many failed attempts.
    - 'DATABASE_ERROR': Unexpected database exception.
    """
    if db_path is None:
        db_path = config.DB_PATH

    # 1. Validate required input
    if not isinstance(username, str) or not isinstance(password, str) or not username.strip() or not password:
        return False, "Username and password are required.", None, "EMPTY_FIELDS"

    # Current UTC time
    if current_time is not None:
        now = current_time if current_time.tzinfo else current_time.replace(tzinfo=timezone.utc)
    else:
        now = datetime.now(timezone.utc)

    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()

            # 2. Retrieve user using parameterized SQL query (case-insensitive username lookup)
            cursor.execute(
                """
                SELECT id, username, password_hash, created_at, last_login_at,
                       failed_attempts, locked_until, is_active
                FROM users
                WHERE username = ? COLLATE NOCASE;
                """,
                (username.strip(),),
            )
            row = cursor.fetchone()

            # 3. Account existence check (Generic message, no activity logged for unknown user)
            if row is None:
                # Perform dummy verification using production PBKDF2 parameters to reduce
                # response-time differences that could allow username enumeration.
                verify_password(password, dummy_hash or DUMMY_PASSWORD_HASH)
                return False, "Invalid username or password.", None, "INVALID_CREDENTIALS"

            user_id = row["id"]

            # 4. Inactive account check
            if row["is_active"] != 1:
                return False, "Account is disabled. Please contact administrator.", None, "ACCOUNT_INACTIVE"

            # 5. Lockout status check
            locked_until_str = row["locked_until"]
            failed_attempts = row["failed_attempts"]

            if locked_until_str:
                # Parse locked_until
                try:
                    clean_ts = locked_until_str.strip()
                    if clean_ts.endswith("Z"):
                        lock_dt = datetime.fromisoformat(clean_ts[:-1]).replace(tzinfo=timezone.utc)
                    elif "+" in clean_ts or "-" in clean_ts[10:]:
                        lock_dt = datetime.fromisoformat(clean_ts)
                    else:
                        lock_dt = datetime.fromisoformat(clean_ts).replace(tzinfo=timezone.utc)
                except Exception:
                    lock_dt = now

                if now < lock_dt:
                    # Lockout is currently ACTIVE
                    # Reject authentication, do not increment failure counter, do not duplicate event
                    remaining_secs = max(1, int((lock_dt - now).total_seconds()) + 1)
                    mins = remaining_secs // 60
                    secs = remaining_secs % 60
                    if mins > 0:
                        time_part = f"{mins}m {secs}s" if secs > 0 else f"{mins}m"
                    else:
                        time_part = f"{secs}s"
                    lock_msg = f"Account temporarily locked. Please try again in {time_part}."
                    return False, lock_msg, None, "ACCOUNT_LOCKED"
                else:
                    # Lockout has EXPIRED
                    # Clear expired locked_until and reset expired failed_attempts
                    cursor.execute(
                        "UPDATE users SET locked_until = NULL, failed_attempts = 0 WHERE id = ?;",
                        (user_id,),
                    )
                    failed_attempts = 0
                    locked_until_str = None

            # 6. Verify password
            is_valid = verify_password(password, row["password_hash"])

            if not is_valid:
                # Password failure
                new_failed = failed_attempts + 1
                record_activity(user_id, EVENT_LOGIN_FAILED, db_path=db_path, conn=conn)

                if new_failed >= config.MAX_FAILED_ATTEMPTS:
                    lock_until_dt = now + timedelta(seconds=config.LOCKOUT_DURATION_SECONDS)
                    new_locked_until = lock_until_dt.isoformat()
                    cursor.execute(
                        "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?;",
                        (new_failed, new_locked_until, user_id),
                    )
                    record_activity(user_id, EVENT_ACCOUNT_LOCKED, db_path=db_path, conn=conn)
                    lock_msg = (
                        f"Account temporarily locked due to {config.MAX_FAILED_ATTEMPTS} failed attempts. "
                        f"Please try again in {config.LOCKOUT_DURATION_MINUTES} minutes."
                    )
                    return False, lock_msg, None, "ACCOUNT_LOCKED"
                else:
                    cursor.execute(
                        "UPDATE users SET failed_attempts = ? WHERE id = ?;",
                        (new_failed, user_id),
                    )
                    return False, "Invalid username or password.", None, "INVALID_CREDENTIALS"

            # 7. Password verification successful!
            # Capture previous login timestamp BEFORE updating
            previous_login_at = row["last_login_at"]
            new_login_at = now.isoformat()

            cursor.execute(
                """
                UPDATE users
                SET failed_attempts = 0, locked_until = NULL, last_login_at = ?
                WHERE id = ?;
                """,
                (new_login_at, user_id),
            )
            record_activity(user_id, EVENT_LOGIN_SUCCESS, db_path=db_path, conn=conn)

            user_data = {
                "user_id": user_id,
                "username": row["username"],  # Preserves stored display case
                "created_at": row["created_at"],
                "previous_login_at": previous_login_at,
                "is_active": row["is_active"],
            }
            return True, "Authentication successful.", user_data, None

    except Exception as ex:
        return False, f"An unexpected database error occurred: {str(ex)}", None, "DATABASE_ERROR"


def change_password(
    user_id: int,
    current_password: str,
    new_password: str,
    confirm_password: str,
    db_path: Optional[Union[str, Path]] = None,
    iterations: Optional[int] = None,
) -> Tuple[bool, str]:
    """
    Changes user password after validating current credentials and new password policy.

    Steps:
    1. Input presence validation.
    2. Confirmation match validation (exact byte match).
    3. New password policy validation via validate_password().
    4. Retrieve user record from SQLite (parameterized query).
    5. Verify current password against stored hash with security.verify_password().
    6. Hash new password with security.hash_password().
    7. Update database record and reset failed_attempts / locked_until.
    8. Record PASSWORD_CHANGED event in login_activity table.

    Returns:
    - (True, "Password updated successfully.") on success.
    - (False, error_message) on any validation or credential mismatch.
    """
    if db_path is None:
        db_path = config.DB_PATH

    if not isinstance(current_password, str) or not current_password:
        return False, "Current password is required."
    if not isinstance(new_password, str) or not new_password:
        return False, "New password is required."

    if new_password != confirm_password:
        return False, "Passwords do not match."

    # Validate against policy
    is_valid, missing_rules = validate_password(new_password)
    if not is_valid:
        if isinstance(missing_rules, list):
            rule_str = missing_rules[0] if missing_rules else "Must satisfy policy"
            return False, f"Password requirements not met: {rule_str}"
        return False, f"Password requirements not met: {missing_rules}"

    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, password_hash, is_active FROM users WHERE id = ?;",
                (user_id,),
            )
            row = cursor.fetchone()
            if row is None or row["is_active"] != 1:
                return False, "User account not found or inactive."

            if not verify_password(current_password, row["password_hash"]):
                return False, "The current password is incorrect."

            # Hash new password
            if iterations is not None:
                new_hash = hash_password(new_password, iterations=iterations)
            else:
                new_hash = hash_password(new_password)

            cursor.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?;",
                (new_hash, user_id),
            )
            record_activity(user_id, EVENT_PASSWORD_CHANGED, db_path=db_path, conn=conn)

        return True, "Password updated successfully."
    except Exception as ex:
        return False, f"An unexpected database error occurred: {str(ex)}"


def get_user_profile(
    user_id: int,
    db_path: Optional[Union[str, Path]] = None,
) -> Optional[Dict[str, Any]]:
    """
    Retrieves user profile details without exposing password hash.

    Returns:
    - dict with keys: 'user_id', 'username', 'created_at', 'last_login_at',
      'failed_attempts', 'locked_until', 'is_active'.
    - None if user is not found.
    """
    if db_path is None:
        db_path = config.DB_PATH

    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, username, created_at, last_login_at,
                       failed_attempts, locked_until, is_active
                FROM users
                WHERE id = ?;
                """,
                (user_id,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return {
                "user_id": row["id"],
                "username": row["username"],
                "created_at": row["created_at"],
                "last_login_at": row["last_login_at"],
                "failed_attempts": row["failed_attempts"],
                "locked_until": row["locked_until"],
                "is_active": row["is_active"],
            }
    except Exception:
        return None
