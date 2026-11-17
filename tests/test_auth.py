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
from datetime import datetime, timedelta, timezone
from pathlib import Path
from activity_service import (
    EVENT_ACCOUNT_LOCKED,
    EVENT_LOGIN_FAILED,
    EVENT_LOGIN_SUCCESS,
    EVENT_PASSWORD_CHANGED,
    get_user_activity,
)
from auth_service import authenticate_user, change_password, get_user_profile, register_user
from config import (
    LOCKOUT_DURATION_MINUTES,
    LOCKOUT_DURATION_SECONDS,
    MAX_FAILED_ATTEMPTS,
    MIN_PBKDF2_ITERATIONS,
)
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


class TestAuthLoginAndSession(unittest.TestCase):
    """Test suite for login authentication, lockout policy, and session integrity."""

    def setUp(self) -> None:
        """Create a temporary directory and fresh SQLite database for each test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db_path = Path(self.temp_dir.name) / "test_auth_login.db"
        init_database(self.test_db_path)

        # Pre-register a standard active user
        self.default_username = "AliceSmith"
        self.default_password = "CorrectHorseBattery99!"
        success, _ = register_user(
            username=self.default_username,
            password=self.default_password,
            confirm_password=self.default_password,
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success)

        # Retrieve registered user ID
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ?;", (self.default_username,))
            self.user_id = cursor.fetchone()["id"]

    def tearDown(self) -> None:
        """Clean up the temporary directory and test database file."""
        self.temp_dir.cleanup()

    def test_login_success_first_time(self) -> None:
        """Verify successful login returns user data and 'previous_login_at' as None on first login."""
        now = datetime(2026, 11, 17, 10, 0, 0, tzinfo=timezone.utc)
        success, msg, user_data, reason = authenticate_user(
            username=self.default_username,
            password=self.default_password,
            db_path=self.test_db_path,
            current_time=now,
        )
        self.assertTrue(success)
        self.assertIn("successful", msg.lower())
        self.assertIsNone(reason)
        self.assertIsNotNone(user_data)
        self.assertEqual(user_data["user_id"], self.user_id)
        self.assertEqual(user_data["username"], self.default_username)
        self.assertIsNone(user_data["previous_login_at"])  # First time login has no previous login
        self.assertEqual(user_data["is_active"], 1)

        # Verify password hash or salt is never in user_data
        self.assertNotIn("password", user_data)
        self.assertNotIn("password_hash", user_data)
        self.assertNotIn("salt", user_data)

        # Verify database state after successful login
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?;", (self.user_id,))
            row = cursor.fetchone()
            self.assertEqual(row["failed_attempts"], 0)
            self.assertIsNone(row["locked_until"])
            self.assertEqual(row["last_login_at"], now.isoformat())

        # Verify LOGIN_SUCCESS activity was recorded
        activities = get_user_activity(self.user_id, db_path=self.test_db_path)
        self.assertEqual(len(activities), 1)
        self.assertEqual(activities[0]["event_type"], EVENT_LOGIN_SUCCESS)

    def test_previous_login_timestamp_capture(self) -> None:
        """Verify previous login timestamp is captured prior to updating last_login_at."""
        t1 = datetime(2026, 11, 17, 10, 0, 0, tzinfo=timezone.utc)
        t2 = datetime(2026, 11, 17, 11, 30, 0, tzinfo=timezone.utc)
        t3 = datetime(2026, 11, 17, 14, 0, 0, tzinfo=timezone.utc)

        # Login 1
        _, _, data1, _ = authenticate_user(
            self.default_username, self.default_password,
            db_path=self.test_db_path, current_time=t1,
        )
        self.assertIsNone(data1["previous_login_at"])

        # Login 2 (Must receive T1 as previous login)
        _, _, data2, _ = authenticate_user(
            self.default_username, self.default_password,
            db_path=self.test_db_path, current_time=t2,
        )
        self.assertEqual(data2["previous_login_at"], t1.isoformat())

        # Login 3 (Must receive T2 as previous login)
        _, _, data3, _ = authenticate_user(
            self.default_username, self.default_password,
            db_path=self.test_db_path, current_time=t3,
        )
        self.assertEqual(data3["previous_login_at"], t2.isoformat())

    def test_case_insensitive_username_login(self) -> None:
        """Verify login succeeds when username case differs (COLLATE NOCASE) and preserves display case."""
        success, _, user_data, _ = authenticate_user(
            username=self.default_username.lower(),  # "alicesmith"
            password=self.default_password,
            db_path=self.test_db_path,
        )
        self.assertTrue(success)
        self.assertEqual(user_data["username"], self.default_username)  # Preserves "AliceSmith"

    def test_login_wrong_password(self) -> None:
        """Verify wrong password increments failed_attempts and records LOGIN_FAILED."""
        success, msg, user_data, reason = authenticate_user(
            username=self.default_username,
            password="WrongPassword123!",
            db_path=self.test_db_path,
        )
        self.assertFalse(success)
        self.assertEqual(msg, "Invalid username or password.")
        self.assertIsNone(user_data)
        self.assertEqual(reason, "INVALID_CREDENTIALS")

        # Verify failed_attempts incremented
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT failed_attempts, locked_until FROM users WHERE id = ?;", (self.user_id,))
            row = cursor.fetchone()
            self.assertEqual(row["failed_attempts"], 1)
            self.assertIsNone(row["locked_until"])

        # Verify LOGIN_FAILED activity recorded
        activities = get_user_activity(self.user_id, db_path=self.test_db_path)
        self.assertEqual(len(activities), 1)
        self.assertEqual(activities[0]["event_type"], EVENT_LOGIN_FAILED)

    def test_login_unknown_username_generic_message_and_no_activity_crash(self) -> None:
        """Verify unknown usernames receive the exact same generic error without FK error."""
        success, msg, user_data, reason = authenticate_user(
            username="nonexistent_ghost_user",
            password="SomePassword123!",
            db_path=self.test_db_path,
        )
        self.assertFalse(success)
        self.assertEqual(msg, "Invalid username or password.")
        self.assertIsNone(user_data)
        self.assertEqual(reason, "INVALID_CREDENTIALS")

    def test_unknown_username_executes_dummy_password_verification(self) -> None:
        """
        Verify that unknown usernames trigger a dummy password verification using
        the precomputed PBKDF2 record to reduce response-time enumeration leakage,
        while returning the standard generic error and logging no activity.
        Note: We do not claim timing equality based on unit test measurements.
        """
        from unittest.mock import patch
        from auth_service import DUMMY_PASSWORD_HASH

        # Ensure the precomputed dummy hash is a valid, well-formed PBKDF2 record
        self.assertFalse(verify_password("AnyPassword123!", DUMMY_PASSWORD_HASH))

        with patch("auth_service.verify_password", return_value=False) as mock_verify:
            success, msg, user_data, reason = authenticate_user(
                username="nonexistent_timing_test_user",
                password="TestSuppliedPassword123!",
                db_path=self.test_db_path,
            )

            self.assertFalse(success)
            self.assertEqual(msg, "Invalid username or password.")
            self.assertIsNone(user_data)
            self.assertEqual(reason, "INVALID_CREDENTIALS")

            # Verify dummy verification was invoked with the supplied password and production dummy record
            mock_verify.assert_called_once_with("TestSuppliedPassword123!", DUMMY_PASSWORD_HASH)

        # Confirm no login activity record was logged for the nonexistent user
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM login_activity;")
            self.assertEqual(cursor.fetchone()["total"], 0)

    def test_login_empty_credentials(self) -> None:
        """Verify empty username or password returns validation error."""
        success, msg, user_data, reason = authenticate_user(
            username="",
            password="",
            db_path=self.test_db_path,
        )
        self.assertFalse(success)
        self.assertIn("required", msg.lower())
        self.assertEqual(reason, "EMPTY_FIELDS")

    def test_login_inactive_account(self) -> None:
        """Verify inactive account is blocked from authenticating."""
        # Deactivate user
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_active = 0 WHERE id = ?;", (self.user_id,))

        success, msg, user_data, reason = authenticate_user(
            username=self.default_username,
            password=self.default_password,
            db_path=self.test_db_path,
        )
        self.assertFalse(success)
        self.assertIn("disabled", msg.lower())
        self.assertEqual(reason, "ACCOUNT_INACTIVE")

    def test_lockout_trigger_at_fifth_consecutive_failure(self) -> None:
        """Verify account locks for 5 minutes (300s) on exactly the 5th consecutive failure."""
        now = datetime(2026, 11, 17, 12, 0, 0, tzinfo=timezone.utc)

        # 4 consecutive failures
        for i in range(1, 5):
            success, msg, _, reason = authenticate_user(
                self.default_username, "BadPass123!",
                db_path=self.test_db_path, current_time=now,
            )
            self.assertFalse(success)
            self.assertEqual(reason, "INVALID_CREDENTIALS")

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT failed_attempts, locked_until FROM users WHERE id = ?;", (self.user_id,))
            row = cursor.fetchone()
            self.assertEqual(row["failed_attempts"], 4)
            self.assertIsNone(row["locked_until"])

        # 5th failure: triggers lockout
        success, msg, _, reason = authenticate_user(
            self.default_username, "BadPass123!",
            db_path=self.test_db_path, current_time=now,
        )
        self.assertFalse(success)
        self.assertEqual(reason, "ACCOUNT_LOCKED")
        self.assertIn("temporarily locked", msg.lower())
        self.assertIn(str(LOCKOUT_DURATION_MINUTES), msg)

        # Check DB locked_until is exactly now + 300s
        expected_locked_until = (now + timedelta(seconds=LOCKOUT_DURATION_SECONDS)).isoformat()
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT failed_attempts, locked_until FROM users WHERE id = ?;", (self.user_id,))
            row = cursor.fetchone()
            self.assertEqual(row["failed_attempts"], 5)
            self.assertEqual(row["locked_until"], expected_locked_until)

        # Verify activity log contains ACCOUNT_LOCKED event
        activities = get_user_activity(self.user_id, db_path=self.test_db_path)
        self.assertEqual(activities[0]["event_type"], EVENT_ACCOUNT_LOCKED)

    def test_active_lockout_blocks_and_does_not_increment_counter(self) -> None:
        """Verify active lockout rejects attempts, displays remaining time, and does not increment counter."""
        lock_start = datetime(2026, 11, 17, 12, 0, 0, tzinfo=timezone.utc)
        # Trigger lockout
        for _ in range(MAX_FAILED_ATTEMPTS):
            authenticate_user(
                self.default_username, "BadPass!",
                db_path=self.test_db_path, current_time=lock_start,
            )

        # Attempt login 1 minute into lockout (4 minutes remaining)
        attempt_time = lock_start + timedelta(minutes=1)
        success, msg, _, reason = authenticate_user(
            self.default_username, self.default_password,  # Even with correct password!
            db_path=self.test_db_path, current_time=attempt_time,
        )
        self.assertFalse(success)
        self.assertEqual(reason, "ACCOUNT_LOCKED")
        self.assertIn("temporarily locked", msg.lower())
        self.assertIn("4m", msg)  # Shows remaining time

        # Counter must still be 5 (did NOT increment to 6)
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT failed_attempts FROM users WHERE id = ?;", (self.user_id,))
            self.assertEqual(cursor.fetchone()["failed_attempts"], 5)

    def test_expired_lockout_resets_and_allows_login(self) -> None:
        """Verify expired lockout clears, resets failure count to 0, and permits successful login."""
        lock_start = datetime(2026, 11, 17, 12, 0, 0, tzinfo=timezone.utc)
        # Lock account
        for _ in range(MAX_FAILED_ATTEMPTS):
            authenticate_user(
                self.default_username, "BadPass!",
                db_path=self.test_db_path, current_time=lock_start,
            )

        # Time after lockout expiration (5 minutes + 1 second)
        post_lockout_time = lock_start + timedelta(seconds=LOCKOUT_DURATION_SECONDS + 1)
        success, msg, user_data, reason = authenticate_user(
            self.default_username, self.default_password,
            db_path=self.test_db_path, current_time=post_lockout_time,
        )
        self.assertTrue(success)
        self.assertIsNotNone(user_data)
        self.assertIsNone(reason)

        # Database state: failed_attempts = 0, locked_until = NULL
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT failed_attempts, locked_until FROM users WHERE id = ?;", (self.user_id,))
            row = cursor.fetchone()
            self.assertEqual(row["failed_attempts"], 0)
            self.assertIsNone(row["locked_until"])

    def test_expired_lockout_failed_attempt_starts_at_one(self) -> None:
        """Verify that after lockout expiration, an incorrect attempt resets and starts at failure count 1."""
        lock_start = datetime(2026, 11, 17, 12, 0, 0, tzinfo=timezone.utc)
        for _ in range(MAX_FAILED_ATTEMPTS):
            authenticate_user(
                self.default_username, "BadPass!",
                db_path=self.test_db_path, current_time=lock_start,
            )

        # Attempt with wrong password after expiration
        post_lockout_time = lock_start + timedelta(seconds=LOCKOUT_DURATION_SECONDS + 1)
        success, msg, _, reason = authenticate_user(
            self.default_username, "StillWrongPass123!",
            db_path=self.test_db_path, current_time=post_lockout_time,
        )
        self.assertFalse(success)
        self.assertEqual(reason, "INVALID_CREDENTIALS")

        # Must be 1, NOT 6!
        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT failed_attempts, locked_until FROM users WHERE id = ?;", (self.user_id,))
            row = cursor.fetchone()
            self.assertEqual(row["failed_attempts"], 1)
            self.assertIsNone(row["locked_until"])


class TestPasswordChange(unittest.TestCase):
    """Test suite for credential update operations and security event auditing."""

    def setUp(self) -> None:
        """Create a temporary directory and fresh SQLite database for each test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db_path = Path(self.temp_dir.name) / "test_password_change.db"
        init_database(self.test_db_path)

        self.username = "BobBuilder"
        self.old_password = "OldStrongPassword123!"
        register_user(
            username=self.username,
            password=self.old_password,
            confirm_password=self.old_password,
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )

        with get_db_connection(self.test_db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ?;", (self.username,))
            self.user_id = cursor.fetchone()["id"]

    def tearDown(self) -> None:
        """Clean up the temporary directory and test database file."""
        self.temp_dir.cleanup()

    def test_change_password_success(self) -> None:
        """Verify successful password update, hash storage, and activity logging."""
        new_password = "BrandNewSecurePassword99!"
        success, msg = change_password(
            user_id=self.user_id,
            current_password=self.old_password,
            new_password=new_password,
            confirm_password=new_password,
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertTrue(success)
        self.assertEqual(msg, "Password updated successfully.")

        # Verify old password no longer works
        old_auth, _, _, _ = authenticate_user(
            self.username, self.old_password, db_path=self.test_db_path
        )
        self.assertFalse(old_auth)

        # Verify new password works
        new_auth, _, _, _ = authenticate_user(
            self.username, new_password, db_path=self.test_db_path
        )
        self.assertTrue(new_auth)

        # Verify PASSWORD_CHANGED activity event
        activities = get_user_activity(self.user_id, db_path=self.test_db_path)
        # Latest activity is the password change (or login if after)
        event_types = [a["event_type"] for a in activities]
        self.assertIn(EVENT_PASSWORD_CHANGED, event_types)

    def test_change_password_wrong_current_password(self) -> None:
        """Verify incorrect current password is rejected with exact requirement message."""
        success, msg = change_password(
            user_id=self.user_id,
            current_password="IncorrectCurrentPass123!",
            new_password="NewValidPassword123!",
            confirm_password="NewValidPassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success)
        self.assertEqual(msg, "The current password is incorrect.")

        # Old password must still authenticate
        auth_ok, _, _, _ = authenticate_user(
            self.username, self.old_password, db_path=self.test_db_path
        )
        self.assertTrue(auth_ok)

    def test_change_password_mismatched_confirmation(self) -> None:
        """Verify mismatched new password and confirmation are rejected."""
        success, msg = change_password(
            user_id=self.user_id,
            current_password=self.old_password,
            new_password="NewValidPassword123!",
            confirm_password="MismatchedPassword123!",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success)
        self.assertEqual(msg, "Passwords do not match.")

    def test_change_password_weak_new_password(self) -> None:
        """Verify new password failing security policy is rejected."""
        success, msg = change_password(
            user_id=self.user_id,
            current_password=self.old_password,
            new_password="weak",
            confirm_password="weak",
            db_path=self.test_db_path,
            iterations=MIN_PBKDF2_ITERATIONS,
        )
        self.assertFalse(success)
        self.assertIn("requirements not met", msg.lower())


if __name__ == "__main__":
    unittest.main()
