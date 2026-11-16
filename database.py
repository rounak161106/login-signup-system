"""
SQLite Database Layer for Login and Signup System.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Context-managed connection handling with guaranteed closure and rollback.
- Foreign key enforcement (PRAGMA foreign_keys = ON).
- Safe, idempotent schema initialization for users and login_activity tables.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Union
from config import DB_PATH


@contextmanager
def get_db_connection(
    db_path: Union[str, Path] = DB_PATH
) -> Generator[sqlite3.Connection, None, None]:
    """
    Context manager for SQLite connections.
    
    Guarantees:
    1. Connection is opened immediately.
    2. Try/finally lifecycle starts immediately after connection creation.
    3. Row factory is configured to sqlite3.Row for named column access.
    4. Foreign key constraint enforcement is enabled on every connection.
    5. Yields the active connection to the caller.
    6. Commits the transaction if no exception occurs.
    7. Rolls back the transaction if any exception occurs.
    8. Closes the connection in the finally block unconditionally.
    """
    conn = sqlite3.connect(str(db_path))
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database(db_path: Union[str, Path] = DB_PATH) -> None:
    """
    Initializes the SQLite database schema idempotently.
    Creates 'users' and 'login_activity' tables if they do not already exist.
    Preserves existing data and constraints.
    """
    # Ensure parent directory exists
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()

        # 1. Users Table
        # Note: The UNIQUE constraint on username automatically creates
        # an underlying index in SQLite; no redundant index is created.
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                last_login_at TEXT,
                failed_attempts INTEGER NOT NULL DEFAULT 0,
                locked_until TEXT,
                is_active INTEGER NOT NULL DEFAULT 1
            );
            """
        )

        # 2. Login Activity Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS login_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            """
        )

        # 3. Activity Index (Optimizes querying logs by user_id)
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_activity_user_id 
            ON login_activity (user_id);
            """
        )
