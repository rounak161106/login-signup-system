"""Focused integration tests for the local authentication service layer."""

import tempfile
import unittest
from pathlib import Path

from activity_service import get_user_activity
from auth_service import (
    authenticate_user,
    change_password,
    get_user_profile,
    register_user,
)
from database import init_database


TEST_PASSWORD = "StrongPass1!"
TEST_ITERATIONS = 10_000  # Keep the suite fast; production defaults remain configured separately.


class AuthServiceTests(unittest.TestCase):
    def setUp(self):
        self._temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._temp_dir.name) / "test-auth.db"
        init_database(self.db_path)

    def tearDown(self):
        self._temp_dir.cleanup()

    def create_user(self, username="demo_user"):
        ok, message = register_user(
            username,
            TEST_PASSWORD,
            TEST_PASSWORD,
            db_path=self.db_path,
            iterations=TEST_ITERATIONS,
        )
        self.assertTrue(ok, message)
        return authenticate_user(username, TEST_PASSWORD, db_path=self.db_path)[2]

    def test_registration_rejects_case_insensitive_duplicate(self):
        user = self.create_user()
        self.assertIsNotNone(user)
        ok, message = register_user(
            "DEMO_USER", TEST_PASSWORD, TEST_PASSWORD,
            db_path=self.db_path, iterations=TEST_ITERATIONS,
        )
        self.assertFalse(ok)
        self.assertIn("taken", message.lower())

    def test_authentication_tracks_failure_then_success(self):
        user = self.create_user()
        ok, _, _, reason = authenticate_user("demo_user", "wrong", db_path=self.db_path)
        self.assertFalse(ok)
        self.assertEqual(reason, "INVALID_CREDENTIALS")

        ok, _, authenticated, _ = authenticate_user(
            "DEMO_USER", TEST_PASSWORD, db_path=self.db_path
        )
        self.assertTrue(ok)
        profile = get_user_profile(authenticated["user_id"], db_path=self.db_path)
        self.assertEqual(profile["failed_attempts"], 0)

        events = get_user_activity(user["user_id"], db_path=self.db_path)
        event_types = {event["event_type"] for event in events}
        self.assertIn("LOGIN_FAILED", event_types)
        self.assertIn("LOGIN_SUCCESS", event_types)

    def test_fifth_failed_attempt_locks_account(self):
        self.create_user()
        result = None
        for _ in range(5):
            result = authenticate_user("demo_user", "wrong", db_path=self.db_path)
        self.assertFalse(result[0])
        self.assertEqual(result[3], "ACCOUNT_LOCKED")

        ok, _, _, reason = authenticate_user(
            "demo_user", TEST_PASSWORD, db_path=self.db_path
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "ACCOUNT_LOCKED")

    def test_password_change_replaces_the_credential(self):
        user = self.create_user()
        ok, message = change_password(
            user["user_id"], TEST_PASSWORD, "BetterPass2@", "BetterPass2@",
            db_path=self.db_path, iterations=TEST_ITERATIONS,
        )
        self.assertTrue(ok, message)
        self.assertFalse(authenticate_user("demo_user", TEST_PASSWORD, db_path=self.db_path)[0])
        self.assertTrue(authenticate_user("demo_user", "BetterPass2@", db_path=self.db_path)[0])


if __name__ == "__main__":
    unittest.main()
