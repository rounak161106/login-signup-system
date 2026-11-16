"""
Automated Unit Tests for User Registration and Authentication Service.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Tests:
- Successful user registration.
- Duplicate username rejection.
- Case-insensitive duplicate rejection (COLLATE NOCASE).
- Invalid username rejection.
- Weak password rejection.
- Mismatched confirmation password rejection.
- Password hash storage integrity (no plaintext passwords).
- Verification of correct password against stored PBKDF2 hash.
- Verification failure of incorrect password.
- Data persistence across multiple independent SQLite connections.
"""

import os
import tempfile
import unittest
from pathlib import Path
from auth_service import register_user
from config import MIN_PBKDF2_ITERATIONS
from database import get_db_connection, init_database
from security import verify_password


class TestAuthRegistration(unittest.TestCase):
    """Test suite for user registration business logic and database persistence."""

    def setUp(self) -> None:
        """Create a temporary directory and fresh SQLite database for each test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db_path = Path(self.temp_dir.name) / "test_auth.db"
        init_database(self.test_db_path)

    def tearDown(self) -> None:
        """Clean up the temporary directory and test database file."""
        self.temp_dir.cleanup()

    def test_successful_registration(self) -> None:
        """Verify valid user registration succeeds and inserts a user record."""
        success, message = register_user(
            username="newuser",
            password="SecurePassword123!",
            confirm_password="SecurePassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success)
        self.assertIn("successfully", message.lower())

        # Verify record exists in database
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?;", ("newuser",))
            row = cursor.fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row["username"], "newuser")
            self.assertEqual(row["failed_attempts"], 0)
            self.assertEqual(row["is_active"], 1)

    def test_duplicate_username_rejected(self) -> None:
        """Verify attempting to register an identical username is rejected."""
        # First registration
        success1, _ = register_user(
            username="alice",
            password="Password123!",
            confirm_password="Password123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success1)

        # Duplicate registration
        success2, msg2 = register_user(
            username="alice",
            password="AnotherPassword123!",
            confirm_password="AnotherPassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success2)
        self.assertIn("already taken", msg2.lower())

    def test_case_insensitive_duplicate_rejected(self) -> None:
        """Verify duplicate check handles case differences like 'Bob' vs 'bob'."""
        success1, _ = register_user(
            username="BobBuilder",
            password="Password123!",
            confirm_password="Password123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success1)

        # Attempt with different case
        success2, msg2 = register_user(
            username="bobbuilder",
            password="DifferentPass123!",
            confirm_password="DifferentPass123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success2)
        self.assertIn("already taken", msg2.lower())

    def test_invalid_username_rejected(self) -> None:
        """Verify invalid usernames fail registration before any DB insert."""
        invalid_names = ["", "ab", "user with space", "user@domain.com"]
        for name in invalid_names:
            success, msg = register_user(
                username=name,
                password="ValidPass123!",
                confirm_password="ValidPass123!",
                db_path=self.test_db_path,
                iterations=MIN_PBKDF2_ITERATIONS,
            )
            self.assertFalse(success)
            self.assertTrue(len(msg) > 0)

    def test_weak_password_rejected(self) -> None:
        """Verify passwords failing policy are rejected with feedback."""
        success, msg = register_user(
            username="validuser",
            password="weak",
            confirm_password="weak",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success)
        self.assertIn("requirements not met", msg.lower())

    def test_mismatched_confirmation_rejected(self) -> None:
        """Verify mismatched password and confirmation are rejected."""
        success, msg = register_user(
            username="validuser",
            password="Password123!",
            confirm_password="Password999!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success)
        self.assertIn("do not match", msg.lower())

    def test_password_hash_stored_not_plaintext(self) -> None:
        """Verify the plaintext password is never stored in the database."""
        plaintext = "SuperSecret123!"
        success, _ = register_user(
            username="cryptouser",
            password=plaintext,
            confirm_password=plaintext,
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success)

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM users WHERE username = ?;", ("cryptouser",))
            row = cursor.fetchone()
            stored_hash = row["password_hash"]

            # Must not contain plaintext
            self.assertNotIn(plaintext, stored_hash)
            # Must adhere to PBKDF2 format
            self.assertTrue(stored_hash.startswith("pbkdf2_sha256$"))

    def test_stored_hash_verifies_correct_password(self) -> None:
        """Verify the registered user's stored hash correctly verifies with verify_password()."""
        password = "CorrectPassword123!"
        register_user(
            username="verifyuser",
            password=password,
            confirm_password=password,
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM users WHERE username = ?;", ("verifyuser",))
            row = cursor.fetchone()
            stored_hash = row["password_hash"]

            self.assertTrue(verify_password(password, stored_hash))
            self.assertFalse(verify_password("IncorrectPassword123!", stored_hash))

    def test_data_persistence_across_connections(self) -> None:
        """Verify that registered users persist when opening separate SQLite connections."""
        register_user(
            username="persistent_user",
            password="SecurePassword123!",
            confirm_password="SecurePassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )

        # Open completely fresh independent connection
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM users WHERE username = ?;", ("persistent_user",))
            self.assertEqual(cursor.fetchone()["cnt"], 1)

    def test_username_case_is_preserved_in_storage(self) -> None:
        """Verify the original username case is preserved exactly when stored."""
        original_username = "RounakPrasad"
        success, _ = register_user(
            username=original_username,
            password="SecurePassword123!",
            confirm_password="SecurePassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success)

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users WHERE username = ?;", (original_username,))
            stored = cursor.fetchone()["username"]
            self.assertEqual(stored, original_username)

    def test_username_with_whitespace_is_rejected_not_silently_trimmed(self) -> None:
        """Verify usernames with leading/trailing spaces are rejected rather than normalized."""
        success, msg = register_user(
            username="  rounak  ",
            password="SecurePassword123!",
            confirm_password="SecurePassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success)
        self.assertIn("cannot contain spaces", msg.lower())

    def test_password_with_spaces_is_not_trimmed(self) -> None:
        """Verify password whitespace is preserved exactly during hashing and verification."""
        exact_password = "  P@ssw0rd123!  "
        success, _ = register_user(
            username="spaced_pass_user",
            password=exact_password,
            confirm_password=exact_password,
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success)

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash FROM users WHERE username = ?;", ("spaced_pass_user",))
            stored_hash = cursor.fetchone()["password_hash"]

            # Exact password with spaces verifies
            self.assertTrue(verify_password(exact_password, stored_hash))
            # Trimmed version MUST NOT verify (proves it was not stripped)
            self.assertFalse(verify_password(exact_password.strip(), stored_hash))


if __name__ == "__main__":
    unittest.main()
