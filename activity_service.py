"""
Activity Service for Login and Signup System.
Handles recording, querying, and formatting authentication and security events.

Supported Canonical Event Types:
- LOGIN_SUCCESS: Successful user login.
- LOGIN_FAILED: Unsuccessful login attempt (incorrect password).
- ACCOUNT_LOCKED: Account temporarily locked due to excessive failed attempts.
- PASSWORD_CHANGED: User password was updated.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from config import DB_PATH
from database import get_db_connection

# Canonical Event Types
EVENT_LOGIN_SUCCESS = "LOGIN_SUCCESS"
EVENT_LOGIN_FAILED = "LOGIN_FAILED"
EVENT_ACCOUNT_LOCKED = "ACCOUNT_LOCKED"
EVENT_PASSWORD_CHANGED = "PASSWORD_CHANGED"

SUPPORTED_EVENTS = {
    EVENT_LOGIN_SUCCESS,
    EVENT_LOGIN_FAILED,
    EVENT_ACCOUNT_LOCKED,
    EVENT_PASSWORD_CHANGED,
}

EVENT_DESCRIPTIONS: Dict[str, str] = {
    EVENT_LOGIN_SUCCESS: "Successful authentication",
    EVENT_LOGIN_FAILED: "Incorrect password attempt",
    EVENT_ACCOUNT_LOCKED: "Account temporarily locked (rate limit)",
    EVENT_PASSWORD_CHANGED: "Master password updated",
}


def get_event_description(event_type: str) -> str:
    """Returns a clean human-readable description for a security event."""
    return EVENT_DESCRIPTIONS.get(event_type, "Security event recorded")


def format_local_timestamp(utc_iso_string: Optional[str]) -> str:
    """
    Converts a stored UTC ISO-8601 timestamp string into a readable local date/time string.
    Example output: '16 Nov 2026, 05:00:14 PM'

    If the string is invalid, None, or empty, returns neutral placeholder '—'.
    """
    if not utc_iso_string or utc_iso_string == "—":
        return "—"

    try:
        # Handle trailing Z or offsets
        clean_str = utc_iso_string.strip()
        if clean_str.endswith("Z"):
            dt_utc = datetime.fromisoformat(clean_str[:-1]).replace(tzinfo=timezone.utc)
        elif "+" in clean_str or "-" in clean_str[10:]:
            dt_utc = datetime.fromisoformat(clean_str)
        else:
            # Assume naive string is UTC
            dt_utc = datetime.fromisoformat(clean_str).replace(tzinfo=timezone.utc)

        # Convert to local system timezone
        dt_local = dt_utc.astimezone()
        return dt_local.strftime("%d %b %Y, %I:%M:%S %p")
    except Exception:
        return utc_iso_string


def record_activity(
    user_id: int,
    event_type: str,
    db_path: Union[str, Path] = DB_PATH,
    conn: Optional[sqlite3.Connection] = None,
) -> None:
    """
    Records a security event in the login_activity table with current UTC timestamp.
    Accepts an optional active connection for transactional execution.
    """
    if event_type not in SUPPORTED_EVENTS:
        event_type = f"CUSTOM_{event_type}"

    now_utc = datetime.now(timezone.utc).isoformat()

    if conn is not None:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO login_activity (user_id, event_type, occurred_at)
            VALUES (?, ?, ?);
            """,
            (user_id, event_type, now_utc),
        )
    else:
        with get_db_connection(db_path) as active_conn:
            cursor = active_conn.cursor()
            cursor.execute(
                """
                INSERT INTO login_activity (user_id, event_type, occurred_at)
                VALUES (?, ?, ?);
                """,
                (user_id, event_type, now_utc),
            )


def get_user_activity(
    user_id: int,
    limit: int = 100,
    db_path: Union[str, Path] = DB_PATH,
) -> List[Dict[str, Any]]:
    """
    Retrieves chronological activity history for a user, latest first.
    Returns list of dicts with:
    - 'id': int
    - 'event_type': str
    - 'occurred_at_utc': str (stored ISO UTC)
    - 'occurred_at_local': str (formatted local time)
    - 'description': str (human-readable status)
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, user_id, event_type, occurred_at
            FROM login_activity
            WHERE user_id = ?
            ORDER BY occurred_at DESC, id DESC
            LIMIT ?;
            """,
            (user_id, limit),
        )
        rows = cursor.fetchall()

    results = []
    for row in rows:
        evt = row["event_type"]
        utc_time = row["occurred_at"]
        results.append({
            "id": row["id"],
            "event_type": evt,
            "occurred_at_utc": utc_time,
            "occurred_at_local": format_local_timestamp(utc_time),
            "description": get_event_description(evt),
        })
    return results
