"""
Automated Unit Tests for Tkinter Desktop GUI and Navigation.
Login and Signup System.

Tests:
- Application window initialization, title, and minimum dimensions.
- Responsive container configuration and screen routing.
- Navigation between all 5 screens (Login, Signup, Dashboard, Activity, Settings).
- Interactive password visibility toggle (Show/Hide).
- Clean destruction and resource cleanup.
"""

import tkinter as tk
from tkinter import ttk
import unittest
from config import APP_TITLE, WINDOW_MIN_HEIGHT, WINDOW_MIN_WIDTH
from ui.app import App
from ui.components import PasswordEntryHelper
from ui.screens.activity import ActivityScreen
from ui.screens.dashboard import DashboardScreen
from ui.screens.login import LoginScreen
from ui.screens.settings import SettingsScreen
from ui.screens.signup import SignupScreen


class TestUIFoundation(unittest.TestCase):
    """Test suite for Tkinter window shell and screen routing."""

    def setUp(self) -> None:
        """Instantiate App instance for each test."""
        self.app = App()
        self.app.update_idletasks()

    def tearDown(self) -> None:
        """Safely destroy application window after each test."""
        if self.app:
            self.app.destroy()

    def test_window_properties(self) -> None:
        """Verify window title, minimum size, and resizability."""
        self.assertEqual(self.app.title(), APP_TITLE)
        min_w, min_h = self.app.minsize()
        self.assertEqual(min_w, WINDOW_MIN_WIDTH)
        self.assertEqual(min_h, WINDOW_MIN_HEIGHT)
        self.assertTrue(self.app.resizable())

    def test_initial_screen_is_login(self) -> None:
        """Verify the application defaults to LoginScreen on startup."""
        self.assertIsInstance(self.app.current_screen, LoginScreen)

    def test_login_screen_has_no_demo_shortcut(self) -> None:
        """Verify the demo dashboard bypass shortcut is absent from LoginScreen."""
        login_screen = self.app.current_screen
        self.assertIsInstance(login_screen, LoginScreen)
        # Verify demo navigation method is completely removed
        self.assertFalse(hasattr(login_screen, "_goto_dashboard_demo"))

        # Verify no button contains demo bypass text
        def find_buttons(widget):
            buttons = []
            for child in widget.winfo_children():
                from tkinter import Button, ttk
                if isinstance(child, (ttk.Button, Button)):
                    buttons.append(child.cget("text"))
                buttons.extend(find_buttons(child))
            return buttons

        button_texts = find_buttons(login_screen)
        for text in button_texts:
            self.assertNotIn("Preview Dashboard", text)
            self.assertNotIn("UI Demo", text)

    def test_navigation_to_signup(self) -> None:
        """Verify routing from LoginScreen to SignupScreen and back."""
        # Navigate to Signup
        self.app.show_screen(SignupScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, SignupScreen)

        # Navigate back to Login
        self.app.show_screen(LoginScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, LoginScreen)

    def test_navigation_full_cycle(self) -> None:
        """Verify navigation guard blocks unauthenticated access and allows authenticated cycle."""
        # Unauthenticated: protected screens redirect to LoginScreen
        self.app.clear_session()
        self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, LoginScreen)

        self.app.show_screen(ActivityScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, LoginScreen)

        self.app.show_screen(SettingsScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, LoginScreen)

        # Authenticated: full navigation cycle operates smoothly
        self.app.session = {
            "user_id": 1,
            "username": "alex",
            "created_at": "2026-11-16T10:00:00Z",
            "previous_login_at": None,
            "is_active": 1,
            "session_started_at": "2026-11-16T10:00:00Z",
        }
        # Login -> Dashboard
        self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, DashboardScreen)

        # Dashboard -> Activity
        self.app.show_screen(ActivityScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, ActivityScreen)

        # Activity -> Dashboard
        self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, DashboardScreen)

        # Dashboard -> Settings
        self.app.show_screen(SettingsScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, SettingsScreen)

        # Settings -> Dashboard
        self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, DashboardScreen)

        # Logout clears session and redirects to LoginScreen
        self.app.current_screen._handle_logout()
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, LoginScreen)
        self.assertFalse(self.app.is_authenticated())

        # Dashboard -> Logout (Login)
        self.app.show_screen(LoginScreen)
        self.app.update_idletasks()
        self.assertIsInstance(self.app.current_screen, LoginScreen)

    def test_password_visibility_toggle(self) -> None:
        """Verify PasswordEntryHelper toggles between '*' mask and plaintext."""
        # LoginScreen has a password_helper attached to card_inner
        login_screen = self.app.current_screen
        self.assertIsInstance(login_screen, LoginScreen)
        helper = login_screen.password_helper
        helper.set("MySecret123!")

        # Initial state: masked
        self.assertEqual(helper.entry.cget("show"), "*")
        self.assertEqual(helper.toggle_btn.cget("text"), "Show")

        # First toggle: visible
        helper.toggle_visibility()
        self.assertEqual(helper.entry.cget("show"), "")
        self.assertEqual(helper.toggle_btn.cget("text"), "Hide")

        # Second toggle: masked
        helper.toggle_visibility()
        self.assertEqual(helper.entry.cget("show"), "*")
        self.assertEqual(helper.toggle_btn.cget("text"), "Show")

    def test_window_resizing_behavior(self) -> None:
        """Verify window responds gracefully to resizing without layout clipping or error."""
        # Test expanding window
        self.app.geometry("1024x720")
        self.app.update_idletasks()
        self.assertEqual(self.app.container.winfo_ismapped(), 1)

        # Test compacting to minimum dimensions
        self.app.geometry(f"{WINDOW_MIN_WIDTH}x{WINDOW_MIN_HEIGHT}")
        self.app.update_idletasks()
        self.assertEqual(self.app.container.winfo_ismapped(), 1)

    def test_signup_screen_components(self) -> None:
        """Verify SignupScreen widgets (password fields, strength bar, policy checklist)."""
        screen = self.app.show_screen(SignupScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, SignupScreen)

        # Verify entry helpers
        self.assertIsNotNone(screen.user_entry)
        self.assertIsNotNone(screen.password_helper)
        self.assertIsNotNone(screen.confirm_helper)

        # Verify password strength widgets
        self.assertIsNotNone(screen.strength_status)
        self.assertIsNotNone(screen.strength_bar)

        # Test confirm password toggle
        screen.confirm_helper.set("ConfirmSecret!")
        screen.confirm_helper.toggle_visibility()
        self.assertEqual(screen.confirm_helper.entry.cget("show"), "")
        screen.confirm_helper.toggle_visibility()
        self.assertEqual(screen.confirm_helper.entry.cget("show"), "*")

    def test_signup_strength_live_update(self) -> None:
        """Verify password strength indicator updates dynamically as text is typed."""
        screen = self.app.show_screen(SignupScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, SignupScreen)

        # Typing weak password
        screen.password_helper.set("weak")
        self.app.update_idletasks()
        self.assertIn("Weak", screen.strength_status.cget("text"))

        # Typing strong password
        screen.password_helper.set("Super#Secure&Pass1234!")
        self.app.update_idletasks()
        self.assertIn("Strong", screen.strength_status.cget("text"))

        # Clearing password
        screen.password_helper.set("")
        self.app.update_idletasks()
        self.assertEqual(screen.strength_status.cget("text"), "Enter password")

    def test_signup_live_policy_checklist_transitions(self) -> None:
        """Verify 5-rule password policy checklist updates dynamically on keystrokes."""
        screen = self.app.show_screen(SignupScreen)
        self.app.update_idletasks()

        # Initial state: all unsatisfied
        for key in ["length", "uppercase", "lowercase", "digit", "special"]:
            self.assertEqual(screen.checklist_rows[key]["icon"].cget("text"), "○")

        # Length + lowercase satisfied
        screen.password_helper.set("abcdefgh")
        self.app.update_idletasks()
        self.assertEqual(screen.checklist_rows["length"]["icon"].cget("text"), "✓")
        self.assertEqual(screen.checklist_rows["lowercase"]["icon"].cget("text"), "✓")
        self.assertEqual(screen.checklist_rows["uppercase"]["icon"].cget("text"), "○")
        self.assertEqual(screen.checklist_rows["digit"]["icon"].cget("text"), "○")
        self.assertEqual(screen.checklist_rows["special"]["icon"].cget("text"), "○")

        # Uppercase satisfied
        screen.password_helper.set("ABCDEFGH")
        self.app.update_idletasks()
        self.assertEqual(screen.checklist_rows["uppercase"]["icon"].cget("text"), "✓")
        self.assertEqual(screen.checklist_rows["lowercase"]["icon"].cget("text"), "○")

        # Digits added
        screen.password_helper.set("Abcdef12")
        self.app.update_idletasks()
        self.assertEqual(screen.checklist_rows["digit"]["icon"].cget("text"), "✓")
        self.assertEqual(screen.checklist_rows["special"]["icon"].cget("text"), "○")

        # All five satisfied
        screen.password_helper.set("Abcdef12!")
        self.app.update_idletasks()
        for key in ["length", "uppercase", "lowercase", "digit", "special"]:
            self.assertEqual(screen.checklist_rows[key]["icon"].cget("text"), "✓")

        # Reset on clearing
        screen.password_helper.set("")
        self.app.update_idletasks()
        for key in ["length", "uppercase", "lowercase", "digit", "special"]:
            self.assertEqual(screen.checklist_rows[key]["icon"].cget("text"), "○")

    def test_signup_live_confirmation_feedback(self) -> None:
        """Verify real-time password matching feedback reflects exact equality."""
        screen = self.app.show_screen(SignupScreen)
        self.app.update_idletasks()

        # Both empty: no feedback
        self.assertEqual(screen.match_feedback.cget("text"), "")

        # Password entered, confirmation empty: no false match
        screen.password_helper.set("Secret123!")
        self.app.update_idletasks()
        self.assertEqual(screen.match_feedback.cget("text"), "")

        # Confirmation only: no false match
        screen.password_helper.set("")
        screen.confirm_helper.set("Secret123!")
        self.app.update_idletasks()
        self.assertEqual(screen.match_feedback.cget("text"), "")

        # Mismatch
        screen.password_helper.set("Secret123!")
        screen.confirm_helper.set("Different123!")
        self.app.update_idletasks()
        self.assertIn("Passwords do not match", screen.match_feedback.cget("text"))

        # Exact match
        screen.confirm_helper.set("Secret123!")
        self.app.update_idletasks()
        self.assertIn("Passwords match", screen.match_feedback.cget("text"))

        # Exact whitespace preservation: space at end of password
        screen.password_helper.set("Secret123! ")
        self.app.update_idletasks()
        self.assertIn("Passwords do not match", screen.match_feedback.cget("text"))

        screen.confirm_helper.set("Secret123! ")
        self.app.update_idletasks()
        self.assertIn("Passwords match", screen.match_feedback.cget("text"))

    def test_signup_independent_password_visibility_toggles(self) -> None:
        """Verify password and confirm toggles operate independently without cross-pollution."""
        screen = self.app.show_screen(SignupScreen)
        self.app.update_idletasks()

        screen.password_helper.set("PassOne123!")
        screen.confirm_helper.set("PassTwo456!")

        # Both initially masked
        self.assertEqual(screen.password_helper.entry.cget("show"), "*")
        self.assertEqual(screen.confirm_helper.entry.cget("show"), "*")

        # Toggle password only
        screen.password_helper.toggle_visibility()
        self.assertEqual(screen.password_helper.entry.cget("show"), "")
        self.assertEqual(screen.confirm_helper.entry.cget("show"), "*")
        self.assertEqual(screen.password_helper.get(), "PassOne123!")
        self.assertEqual(screen.confirm_helper.get(), "PassTwo456!")

        # Toggle confirm
        screen.confirm_helper.toggle_visibility()
        self.assertEqual(screen.password_helper.entry.cget("show"), "")
        self.assertEqual(screen.confirm_helper.entry.cget("show"), "")

        # Toggle password back to masked
        screen.password_helper.toggle_visibility()
        self.assertEqual(screen.password_helper.entry.cget("show"), "*")
        self.assertEqual(screen.confirm_helper.entry.cget("show"), "")

    def test_signup_form_validation_and_registration_workflow(self) -> None:
        """Verify registration submission, validation rejection, and successful redirection."""
        import tempfile
        from pathlib import Path
        import config
        from database import init_database

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_db = Path(tmpdir) / "test_reg.db"
            init_database(temp_db)
            orig_db = config.DB_PATH
            config.DB_PATH = temp_db

            try:
                screen = self.app.show_screen(SignupScreen)
                self.app.update_idletasks()

                # Empty username rejection
                screen.user_var.set("")
                screen.password_helper.set("ValidPass123!")
                screen.confirm_helper.set("ValidPass123!")
                screen._handle_signup_click()
                self.app.update_idletasks()
                self.assertIn("Username cannot be empty", screen.banner.label.cget("text"))

                # Invalid password rejection
                screen.user_var.set("validuser")
                screen.password_helper.set("short")
                screen.confirm_helper.set("short")
                screen._handle_signup_click()
                self.app.update_idletasks()
                self.assertIn("Password requirements not met", screen.banner.label.cget("text"))

                # Mismatched confirmation rejection
                screen.password_helper.set("ValidPass123!")
                screen.confirm_helper.set("DifferentPass123!")
                screen._handle_signup_click()
                self.app.update_idletasks()
                self.assertIn("Passwords do not match", screen.banner.label.cget("text"))

                # Successful registration
                screen.confirm_helper.set("ValidPass123!")
                screen._handle_signup_click()
                self.app.update_idletasks()

                # Verified transition to LoginScreen
                self.assertIsInstance(self.app.current_screen, LoginScreen)
                self.assertIn("Account created successfully", self.app.current_screen.banner.label.cget("text"))

                # Duplicate username rejection
                signup_again = self.app.show_screen(SignupScreen)
                self.app.update_idletasks()
                signup_again.user_var.set("validuser")
                signup_again.password_helper.set("ValidPass123!")
                signup_again.confirm_helper.set("ValidPass123!")
                signup_again._handle_signup_click()
                self.app.update_idletasks()
                self.assertIn("already taken", signup_again.banner.label.cget("text"))

            finally:
                config.DB_PATH = orig_db

    def test_login_screen_success_message_display(self) -> None:
        """Verify LoginScreen displays redirected registration success banner."""
        screen = self.app.show_screen(
            LoginScreen,
            success_message="Account created successfully. Please log in.",
        )
        self.app.update_idletasks()
        self.assertIsInstance(screen, LoginScreen)
        self.assertIn("Account created successfully", screen.banner.label.cget("text"))

    def test_dashboard_screen_components(self) -> None:
        """Verify DashboardScreen components, navigation guard, placeholders, and populated session."""
        # 1. Unauthenticated session: redirects to LoginScreen
        self.app.clear_session()
        screen_unauth = self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen_unauth, LoginScreen)

        # 2. Authenticated first-time session (previous_login_at is None): verify "No previous sign-in"
        self.app.session = {
            "user_id": 42,
            "username": "alex_hunter",
            "is_active": 1,
            "created_at": "2026-11-16T10:00:00Z",
            "previous_login_at": None,
            "failed_attempts": 0,
            "recent_event": "LOGIN_SUCCESS",
            "recent_event_time": "2026-11-16T14:30:00Z",
        }
        screen_auth = self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen_auth, DashboardScreen)
        self.assertEqual(screen_auth.username, "alex_hunter")
        self.assertEqual(screen_auth.account_status, "Active")
        self.assertEqual(screen_auth.failed_attempts_str, "0 recorded")
        self.assertEqual(screen_auth.prev_login, "No previous sign-in")

        # 3. Subsequent session with previous login: verify formatted timestamp
        self.app.session["previous_login_at"] = "2026-11-16T14:30:00Z"
        screen_subsequent = self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertNotEqual(screen_subsequent.prev_login, "No previous sign-in")
        self.assertNotEqual(screen_subsequent.prev_login, "—")

        # 4. Inactive/locked account status
        self.app.session["is_active"] = 0
        screen_locked = self.app.show_screen(DashboardScreen)
        self.app.update_idletasks()
        self.assertEqual(screen_locked.account_status, "Locked / Inactive")

        # 5. Verify no academic branding or internal crypto telemetry in UI text
        def get_all_text(widget):
            texts = []
            for child in widget.winfo_children():
                from tkinter import Label, ttk
                if isinstance(child, (ttk.Label, Label, tk.Button)):
                    try:
                        texts.append(child.cget("text"))
                    except Exception:
                        pass
                texts.extend(get_all_text(child))
            return texts

        all_text = " ".join(get_all_text(screen_locked))
        self.assertNotIn("CSM 216", all_text)
        self.assertNotIn("Rounak Prasad", all_text)
        self.assertNotIn("PBKDF2", all_text)
        self.assertNotIn("600k", all_text)
        self.assertIn("LOGIN AND SIGNUP SYSTEM", all_text)
        self.assertIn("Account Overview", all_text)

    def test_activity_screen_table_and_empty_state(self) -> None:
        """Verify ActivityScreen Treeview columns, empty state, row population, and timestamp formatting."""
        # 1. Unauthenticated session redirects to LoginScreen
        self.app.clear_session()
        screen_unauth = self.app.show_screen(ActivityScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen_unauth, LoginScreen)

        # 2. Authenticated session with no records -> empty state
        self.app.session = {"user_id": 99999, "username": "audit_tester", "is_active": 1}
        screen = self.app.show_screen(ActivityScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, ActivityScreen)

        # Check treeview columns
        expected_cols = ("event", "timestamp", "status")
        self.assertEqual(screen.tree["columns"], expected_cols)

        # Verify empty state widget is active and displayed
        self.assertTrue(screen.empty_frame.winfo_ismapped())
        self.assertFalse(screen.table_frame.winfo_ismapped())

        # Verify no emojis in empty state text
        def get_all_text(widget):
            texts = []
            for child in widget.winfo_children():
                from tkinter import Label, ttk
                if isinstance(child, (ttk.Label, Label)):
                    try:
                        texts.append(child.cget("text"))
                    except Exception:
                        pass
                texts.extend(get_all_text(child))
            return texts

        empty_texts = " ".join(get_all_text(screen.empty_frame))
        self.assertIn("No Activity History", empty_texts)
        self.assertIn("No authentication events have been recorded", empty_texts)
        self.assertNotIn("📋", empty_texts)

        # Populate with test events
        sample_records = [
            {
                "event_type": "LOGIN_SUCCESS",
                "occurred_at": "2026-11-16T17:00:14Z",
                "description": "Successful authentication",
            },
            {
                "event_type": "PASSWORD_CHANGED",
                "occurred_at": "2026-11-16T16:45:00Z",
                "description": "Master password updated",
            },
            {
                "event_type": "LOGIN_FAILED",
                "occurred_at": "2026-11-16T15:20:00Z",
                "description": "Incorrect password attempt",
            },
            {
                "event_type": "ACCOUNT_LOCKED",
                "occurred_at": "2026-11-16T14:10:00Z",
                "description": "Account temporarily locked (rate limit)",
            },
        ]
        screen.populate_records(sample_records)
        self.app.update_idletasks()

        # Table should now be visible and empty frame hidden
        self.assertTrue(screen.table_frame.winfo_ismapped())
        self.assertFalse(screen.empty_frame.winfo_ismapped())

        children = screen.tree.get_children()
        self.assertEqual(len(children), 4)

        # Verify row 0 values
        row0 = screen.tree.item(children[0])
        self.assertEqual(row0["values"][0], "LOGIN_SUCCESS")
        self.assertIn("2026", str(row0["values"][1]))
        self.assertEqual(row0["values"][2], "Successful authentication")
        self.assertEqual(row0["tags"], ["row_even"])

        # Verify alternating tags
        row1 = screen.tree.item(children[1])
        self.assertEqual(row1["tags"], ["row_odd"])

        # Clearing records returns to empty state
        screen.populate_records([])
        self.app.update_idletasks()
        self.assertTrue(screen.empty_frame.winfo_ismapped())
        self.assertFalse(screen.table_frame.winfo_ismapped())

    def test_settings_screen_components(self) -> None:
        """Verify SettingsScreen password change fields, toggles, strength meter, and validation presentation."""
        # 1. Unauthenticated session redirects to LoginScreen
        self.app.clear_session()
        screen_unauth = self.app.show_screen(SettingsScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen_unauth, LoginScreen)

        # 2. Authenticated session
        self.app.session = {
            "user_id": 42,
            "username": "alex_hunter",
            "is_active": 1,
            "created_at": "2026-11-16T10:00:00Z",
        }

        screen = self.app.show_screen(SettingsScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, SettingsScreen)

        # Profile fields
        self.assertEqual(screen.username, "alex_hunter")
        self.assertEqual(screen.account_status, "Active")

        # Password helpers existence
        self.assertIsNotNone(screen.current_pass_helper)
        self.assertIsNotNone(screen.new_pass_helper)
        self.assertIsNotNone(screen.confirm_new_helper)
        self.assertIsNotNone(screen.banner)
        self.assertIsNotNone(screen.match_feedback)

        # 1. Independent visibility toggles
        self.assertEqual(screen.current_pass_helper.entry.cget("show"), "*")
        self.assertEqual(screen.new_pass_helper.entry.cget("show"), "*")
        self.assertEqual(screen.confirm_new_helper.entry.cget("show"), "*")

        screen.new_pass_helper.toggle_visibility()
        self.assertEqual(screen.current_pass_helper.entry.cget("show"), "*")
        self.assertEqual(screen.new_pass_helper.entry.cget("show"), "")
        self.assertEqual(screen.confirm_new_helper.entry.cget("show"), "*")

        screen.new_pass_helper.toggle_visibility()
        self.assertEqual(screen.new_pass_helper.entry.cget("show"), "*")

        # 2. Live Strength Meter on new password
        screen.new_pass_helper.set("abc")
        self.app.update_idletasks()
        self.assertIn("Weak", screen.strength_status.cget("text"))

        screen.new_pass_helper.set("Correct-Horse-Battery-Staple-99!")
        self.app.update_idletasks()
        self.assertIn("Strong", screen.strength_status.cget("text"))

        # 3. Live Confirmation Match
        screen.new_pass_helper.set("ValidPass123!")
        screen.confirm_new_helper.set("Mismatch456!")
        self.app.update_idletasks()
        self.assertIn("Passwords do not match", screen.match_feedback.cget("text"))

        screen.confirm_new_helper.set("ValidPass123!")
        self.app.update_idletasks()
        self.assertIn("Passwords match", screen.match_feedback.cget("text"))

        # 4. Form Validation Handling
        # Current password empty
        screen.current_pass_helper.set("")
        screen._handle_update_password()
        self.assertIn("Current password is required", screen.banner.label.cget("text"))

        # New password empty
        screen.current_pass_helper.set("OldPass123!")
        screen.new_pass_helper.set("")
        screen._handle_update_password()
        self.assertIn("New password is required", screen.banner.label.cget("text"))

        # Weak new password failing policy
        screen.new_pass_helper.set("short")
        screen.confirm_new_helper.set("short")
        screen._handle_update_password()
        self.assertIn("Password requirements not met", screen.banner.label.cget("text"))

        # 5. Fluid Keyboard Navigation with Return Key
        screen.current_pass_helper.set("CurPass123!")
        screen.current_pass_helper.entry.focus_force()
        self.app.update_idletasks()
        screen.current_pass_helper.entry.event_generate("<Return>", keysym="Return")
        self.app.update_idletasks()
        self.assertEqual(self.app.focus_get(), screen.new_pass_helper.entry)

        screen.new_pass_helper.entry.event_generate("<Return>", keysym="Return")
        self.app.update_idletasks()
        self.assertEqual(self.app.focus_get(), screen.confirm_new_helper.entry)

        # Passwords mismatch
        screen.new_pass_helper.set("ValidPass123!")
        screen.confirm_new_helper.set("DifferentPass123!")
        screen._handle_update_password()
        self.assertIn("Passwords do not match", screen.banner.label.cget("text"))

        # Valid format executes real credential check against database
        screen.confirm_new_helper.set("ValidPass123!")
        screen.current_pass_helper.set("WrongCurrentPass123!")
        screen._handle_update_password()
        banner_text = screen.banner.label.cget("text").lower()
        self.assertTrue("incorrect" in banner_text or "not found" in banner_text)

    def test_login_screen_split_pane_structure(self) -> None:
        """Verify LoginScreen uses 40/60 asymmetric grid column weights."""
        screen = self.app.show_screen(LoginScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, LoginScreen)
        col0 = screen.grid_columnconfigure(0)
        col1 = screen.grid_columnconfigure(1)
        col2 = screen.grid_columnconfigure(2)
        self.assertEqual(col0["weight"], 4)
        self.assertEqual(col1["weight"], 0)
        self.assertEqual(col2["weight"], 6)

    def test_login_screen_editorial_branding_and_no_academic_labels(self) -> None:
        """Verify academic identifiers are absent from user-facing LoginScreen text."""
        screen = self.app.show_screen(LoginScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, LoginScreen)

        def get_all_text(widget):
            texts = []
            for child in widget.winfo_children():
                from tkinter import Label, ttk
                if isinstance(child, (ttk.Label, Label)):
                    texts.append(child.cget("text"))
                texts.extend(get_all_text(child))
            return texts

        all_texts = get_all_text(screen)
        joined = " ".join(all_texts)
        self.assertNotIn("CSM 216", joined)
        self.assertNotIn("Rounak Prasad", joined)
        self.assertIn("LOGIN AND SIGNUP SYSTEM", joined)
        self.assertIn("ACCOUNT ACCESS", joined)
        self.assertIn("Sign in", joined)

    def test_message_banner_fixed_height_zero_layout_shift(self) -> None:
        """Verify MessageBanner with reserve_space=True does not collapse on clear()."""
        screen = self.app.show_screen(LoginScreen)
        self.app.update_idletasks()
        banner = screen.banner
        self.assertTrue(banner.frame.winfo_ismapped())

        banner.show_error("Test Error")
        self.app.update_idletasks()
        self.assertTrue(banner.frame.winfo_ismapped())
        self.assertIn("Test Error", banner.label.cget("text"))

        banner.clear()
        self.app.update_idletasks()
        self.assertTrue(banner.frame.winfo_ismapped())
        self.assertEqual(banner.label.cget("text"), "")

    def test_login_screen_actions_and_keyboard_nav(self) -> None:
        """Verify LoginScreen credential verification and Enter key event bindings."""
        screen = self.app.show_screen(LoginScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, LoginScreen)

        # Empty credentials
        screen._handle_login_click()
        self.assertIn("Username and password are required", screen.banner.label.cget("text"))

        # Populated username only
        screen.user_var.set("alice")
        screen._handle_login_click()
        self.assertIn("Username and password are required", screen.banner.label.cget("text"))

        # Invalid credentials submission
        screen.password_helper.set("WrongPassword123!")
        screen._handle_login_click()
        self.assertIn("Invalid username or password", screen.banner.label.cget("text"))

        # Verify Enter key bindings are configured
        self.assertTrue(bool(screen.user_entry.bind("<Return>")))
        self.assertTrue(bool(screen.password_helper.entry.bind("<Return>")))

    def test_session_management_and_security(self) -> None:
        """Verify App session helper methods and exclusion of sensitive cryptographic secrets."""
        self.app.clear_session()
        self.assertFalse(self.app.is_authenticated())
        self.assertIsNone(self.app.session.get("user_id"))

        # Populate session
        self.app.session["user_id"] = 101
        self.app.session["username"] = "SessionTestUser"
        self.assertTrue(self.app.is_authenticated())

        # Verify no sensitive fields in session dictionary
        self.assertNotIn("password", self.app.session)
        self.assertNotIn("password_hash", self.app.session)
        self.assertNotIn("salt", self.app.session)

        # Clear session
        self.app.clear_session()
        self.assertFalse(self.app.is_authenticated())
        self.assertIsNone(self.app.session.get("user_id"))

    def test_login_screen_end_to_end_submission(self) -> None:
        """Verify complete LoginScreen submission workflow transitions to DashboardScreen."""
        import uuid
        from auth_service import register_user
        from config import MIN_PBKDF2_ITERATIONS
        test_user = f"log_{uuid.uuid4().hex[:10]}"
        test_pass = "SecurePass123!"
        register_user(test_user, test_pass, test_pass, iterations=MIN_PBKDF2_ITERATIONS)

        self.app.clear_session()
        screen = self.app.show_screen(LoginScreen)
        self.app.update_idletasks()

        screen.user_var.set(test_user)
        screen.password_helper.set(test_pass)
        screen._handle_login_click()
        self.app.update_idletasks()

        # Transition to DashboardScreen
        self.assertIsInstance(self.app.current_screen, DashboardScreen)
        self.assertTrue(self.app.is_authenticated())
        self.assertEqual(self.app.session.get("username"), test_user)
        self.assertNotIn("password", self.app.session)

    def test_settings_password_change_end_to_end(self) -> None:
        """Verify password update via SettingsScreen updates database and shows genuine success banner."""
        import uuid
        from auth_service import authenticate_user, register_user
        from config import MIN_PBKDF2_ITERATIONS
        user_name = f"pwd_{uuid.uuid4().hex[:10]}"
        old_pwd = "InitialPass123!"
        new_pwd = "UpdatedPassword99!"
        register_user(user_name, old_pwd, old_pwd, iterations=MIN_PBKDF2_ITERATIONS)

        # Authenticate user to obtain user_id
        _, _, user_data, _ = authenticate_user(user_name, old_pwd)
        self.app.session = {
            "user_id": user_data["user_id"],
            "username": user_data["username"],
            "created_at": user_data["created_at"],
            "previous_login_at": user_data["previous_login_at"],
            "is_active": user_data["is_active"],
            "session_started_at": "2026-11-17T10:00:00Z",
        }

        screen = self.app.show_screen(SettingsScreen)
        self.app.update_idletasks()
        self.assertIsInstance(screen, SettingsScreen)

        # Enter password change details
        screen.current_pass_helper.set(old_pwd)
        screen.new_pass_helper.set(new_pwd)
        screen.confirm_new_helper.set(new_pwd)
        screen._handle_update_password()
        self.app.update_idletasks()

        # Banner displays genuine success
        self.assertIn("Password updated successfully", screen.banner.label.cget("text"))
        # Fields are cleared
        self.assertEqual(screen.current_pass_helper.get(), "")
        self.assertEqual(screen.new_pass_helper.get(), "")
        self.assertEqual(screen.confirm_new_helper.get(), "")


if __name__ == "__main__":
    unittest.main()
