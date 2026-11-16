"""
Automated Unit Tests for SQLite Database Layer.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Tests:
- Table creation and schema structure.
- Idempotent database initialization.
- Unique username constraint enforcement.
- Case-insensitive username uniqueness (COLLATE NOCASE).
- Foreign key enforcement and cascade behavior.
- Data persistence across independent connections.
- Transaction commit behavior.
- Transaction rollback behavior on exceptions.
- Guaranteed connection closure in finally block.
"""

import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from database import get_db_connection, init_database


class TestDatabaseLayer(unittest.TestCase):
    """Test suite for SQLite database connection management and schema integrity."""

    def setUp(self) -> None:
        """Create a temporary directory and fresh SQLite database file for each test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db_path = Path(self.temp_dir.name) / "test_app.db"
        init_database(self.test_db_path)

    def tearDown(self) -> None:
        """Clean up the temporary directory and test database file."""
        self.temp_dir.cleanup()

    def test_schema_initialization_creates_tables(self) -> None:
        """Verify that 'users' and 'login_activity' tables and indexes are created."""
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
            )
            tables = [row["name"] for row in cursor.fetchall()]
            self.assertIn("users", tables)
            self.assertIn("login_activity", tables)

            # Verify login_activity index exists
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='index' AND name='idx_activity_user_id';"
            )
            index_row = cursor.fetchone()
            self.assertIsNotNone(index_row)

    def test_schema_initialization_is_idempotent(self) -> None:
        """Verify calling init_database multiple times does not corrupt or wipe existing data."""
        with get_db_connection(self.test_db_path) as conn:
            conn.execute(
                """
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?);
                """,
                ("rounak", "mock_hash_val", "2026-11-16T12:00:00Z"),
            )

        # Call init_database a second time on the same database file
        init_database(self.test_db_path)

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users WHERE username = ?;", ("rounak",))
            row = cursor.fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row["username"], "rounak")

    def test_unique_username_constraint(self) -> None:
        """Verify inserting duplicate usernames raises an IntegrityError."""
        with get_db_connection(self.test_db_path) as conn:
            conn.execute(
                """
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?);
                """,
                ("testuser", "mock_hash_1", "2026-11-16T12:00:00Z"),
            )

        # Attempt to insert identical username in a separate connection
        with self.assertRaises(sqlite3.IntegrityError):
            with get_db_connection(self.test_db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO users (username, password_hash, created_at)
                    VALUES (?, ?, ?);
                    """,
                    ("testuser", "mock_hash_2", "2026-11-16T12:05:00Z"),
                )

    def test_case_insensitive_username_uniqueness(self) -> None:
        """Verify COLLATE NOCASE blocks variations like 'User' vs 'user'."""
        with get_db_connection(self.test_db_path) as conn:
            conn.execute(
                """
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?);
                """,
                ("JohnDoe", "mock_hash_1", "2026-11-16T12:00:00Z"),
            )

        with self.assertRaises(sqlite3.IntegrityError):
            with get_db_connection(self.test_db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO users (username, password_hash, created_at)
                    VALUES (?, ?, ?);
                    """,
                    ("johndoe", "mock_hash_2", "2026-11-16T12:05:00Z"),
                )

    def test_foreign_key_enforcement(self) -> None:
        """Verify inserting login_activity for a nonexistent user_id raises an IntegrityError."""
        with self.assertRaises(sqlite3.IntegrityError):
            with get_db_connection(self.test_db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO login_activity (user_id, event_type, occurred_at)
                    VALUES (?, ?, ?);
                    """,
                    (999, "LOGIN_FAILED", "2026-11-16T12:00:00Z"),
                )

    def test_foreign_key_cascade_deletion(self) -> None:
        """Verify deleting a user cascades and removes their login_activity records."""
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?);
                """,
                ("alex", "mock_hash_alex", "2026-11-16T12:00:00Z"),
            )
            user_id = cursor.lastrowid

            conn.execute(
                """
                INSERT INTO login_activity (user_id, event_type, occurred_at)
                VALUES (?, ?, ?);
                """,
                (user_id, "LOGIN_SUCCESS", "2026-11-16T12:01:00Z"),
            )

        # Delete user
        with get_db_connection(self.test_db_path) as conn:
            conn.execute("DELETE FROM users WHERE id = ?;", (user_id,))

        # Verify activity row was cascaded
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM login_activity WHERE user_id = ?;", (user_id,))
            self.assertEqual(cursor.fetchone()["cnt"], 0)

    def test_data_persistence_across_connections(self) -> None:
        """Verify that committed data in one connection persists into subsequent connections."""
        with get_db_connection(self.test_db_path) as conn1:
            conn1.execute(
                """
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?);
                """,
                ("persistent_user", "hash_p", "2026-11-16T12:00:00Z"),
            )

        # Independent connection reading data
        with get_db_connection(self.test_db_path) as conn2:
            cursor = conn2.cursor()
            cursor.execute("SELECT username FROM users WHERE username = ?;", ("persistent_user",))
            row = cursor.fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row["username"], "persistent_user")

    def test_transaction_rollback_on_exception(self) -> None:
        """Verify that unhandled exceptions roll back uncommitted changes."""
        try:
            with get_db_connection(self.test_db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO users (username, password_hash, created_at)
                    VALUES (?, ?, ?);
                    """,
                    ("failed_transaction_user", "hash_f", "2026-11-16T12:00:00Z"),
                )
                # Intentionally trigger an exception before exiting the with block
                raise RuntimeError("Simulated transaction failure.")
        except RuntimeError:
            pass

        # Verify that failed_transaction_user was rolled back and is not in the database
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE username = ?;",
                ("failed_transaction_user",),
            )
            self.assertIsNone(cursor.fetchone())

    def test_connection_is_closed_after_context_exit(self) -> None:
        """Verify that the SQLite connection is closed after exiting get_db_connection."""
        saved_conn = None
        with get_db_connection(self.test_db_path) as conn:
            saved_conn = conn
            # Connection is active inside block
            conn.execute("SELECT 1;")

        # Outside the with-block, connection must be closed
        self.assertIsNotNone(saved_conn)
        with self.assertRaises(sqlite3.ProgrammingError):
            saved_conn.execute("SELECT 1;")


if __name__ == "__main__":
    unittest.main()
