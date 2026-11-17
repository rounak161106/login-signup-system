"""
Unit Tests for Activity Service and Timestamp Formatting.
Login and Signup System.
"""

import tempfile
import unittest
from pathlib import Path
from activity_service import (
    EVENT_ACCOUNT_LOCKED,
    EVENT_LOGIN_FAILED,
    EVENT_LOGIN_SUCCESS,
    EVENT_PASSWORD_CHANGED,
    format_local_timestamp,
    get_event_description,
    get_user_activity,
    record_activity,
)
from database import get_db_connection, init_database


class TestActivityService(unittest.TestCase):
    """Test suite for activity_service functions and timestamp operations."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_activity.db"
        init_database(self.db_path)

        # Create a test user in database
        with get_db_connection(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, created_at)
                VALUES (?, ?, ?);
                """,
                ("audit_user", "dummy_hash", "2026-11-16T10:00:00Z"),
            )
            self.user_id = cursor.lastrowid

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_format_local_timestamp_valid_utc_iso(self) -> None:
        """Verify format_local_timestamp correctly formats ISO-8601 UTC strings."""
        ts = "2026-11-16T17:00:14Z"
        formatted = format_local_timestamp(ts)
        self.assertNotEqual(formatted, "—")
        self.assertIn("2026", formatted)
        self.assertIn("Nov", formatted)

    def test_format_local_timestamp_none_or_empty(self) -> None:
        """Verify format_local_timestamp returns '—' for missing or empty input."""
        self.assertEqual(format_local_timestamp(None), "—")
        self.assertEqual(format_local_timestamp(""), "—")
        self.assertEqual(format_local_timestamp("—"), "—")

    def test_get_event_description_all_canonical_types(self) -> None:
        """Verify get_event_description returns clear descriptions for all 4 types."""
        self.assertIn("Successful authentication", get_event_description(EVENT_LOGIN_SUCCESS))
        self.assertIn("Incorrect password", get_event_description(EVENT_LOGIN_FAILED))
        self.assertIn("locked", get_event_description(EVENT_ACCOUNT_LOCKED))
        self.assertIn("password", get_event_description(EVENT_PASSWORD_CHANGED).lower())

        # Unknown event fallback
        self.assertEqual(get_event_description("UNKNOWN_CUSTOM"), "Security event recorded")

    def test_record_and_retrieve_user_activity(self) -> None:
        """Verify recording events and retrieving them in chronological order (latest first)."""
        # Initially empty
        initial = get_user_activity(self.user_id, db_path=self.db_path)
        self.assertEqual(len(initial), 0)

        # Record events sequentially
        record_activity(self.user_id, EVENT_LOGIN_FAILED, db_path=self.db_path)
        record_activity(self.user_id, EVENT_LOGIN_SUCCESS, db_path=self.db_path)
        record_activity(self.user_id, EVENT_PASSWORD_CHANGED, db_path=self.db_path)

        activities = get_user_activity(self.user_id, db_path=self.db_path)
        self.assertEqual(len(activities), 3)

        # Order must be latest first
        self.assertEqual(activities[0]["event_type"], EVENT_PASSWORD_CHANGED)
        self.assertEqual(activities[1]["event_type"], EVENT_LOGIN_SUCCESS)
        self.assertEqual(activities[2]["event_type"], EVENT_LOGIN_FAILED)

        # Verify formatted local timestamps and descriptions
        for act in activities:
            self.assertTrue(bool(act["occurred_at_utc"]))
            self.assertNotEqual(act["occurred_at_local"], "—")
            self.assertTrue(bool(act["description"]))


if __name__ == "__main__":
    unittest.main()
