"""
Authentication and User Account Business Logic.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Phase 3 Focus:
- User registration coordination.
- Input validation orchestration.
- Duplicate username detection.
- PBKDF2 password hashing.
- Atomic database persistence with integrity error handling.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Tuple, Union
import config
from database import get_db_connection
from security import hash_password
from validators import validate_password, validate_username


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
