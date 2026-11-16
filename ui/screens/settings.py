"""
Settings Screen for Desktop Application.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Header with 'Back to Dashboard' navigation.
- Account information section.
- Change Password section with Show/Hide toggles.
- Validation message banner.
- Logout action.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING
from config import MAX_FAILED_ATTEMPTS
from ui.components import MessageBanner, PasswordEntryHelper, create_card
from ui.theme import (
    COLOR_BG,
    COLOR_CARD,
    COLOR_PRIMARY,
    COLOR_TEXT_HEADING,
    COLOR_TEXT_MUTED,
    FONT_CARD_TITLE,
    FONT_LABEL,
    FONT_SMALL,
    FONT_TITLE,
)

if TYPE_CHECKING:
    from ui.app import App


class SettingsScreen(ttk.Frame):
    """Screen 5: Account Settings interface."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        raw_username = self.app.session.get("username")
        self.username = raw_username if raw_username else "—"
        self.created_at = self.app.session.get("created_at") or "—"

        self._build_ui()

    def _build_ui(self) -> None:
        """Constructs the settings screen layout."""
        container = ttk.Frame(self, style="TFrame")
        container.pack(fill="both", expand=True, padx=32, pady=24)

        # 1. Header with Back Navigation
        header_bar = ttk.Frame(container, style="TFrame")
        header_bar.pack(fill="x", pady=(0, 16))

        back_btn = ttk.Button(
            header_bar,
            text="← Back to Dashboard",
            style="Secondary.TButton",
            command=self._goto_dashboard,
            cursor="hand2",
        )
        back_btn.pack(side="left")

        title_frame = ttk.Frame(container, style="TFrame")
        title_frame.pack(fill="x", pady=(0, 16))

        title = ttk.Label(
            title_frame,
            text="Account Settings",
            style="Title.TLabel",
        )
        title.pack(anchor="w")

        sub = ttk.Label(
            title_frame,
            text="Manage your personal profile and update your account security credentials.",
            style="Subtitle.TLabel",
        )
        sub.pack(anchor="w", pady=(2, 0))

        # 2. Main Content Grid (Left: Profile Info, Right: Change Password)
        grid_frame = ttk.Frame(container, style="TFrame")
        grid_frame.pack(fill="both", expand=True)
        grid_frame.grid_columnconfigure(0, weight=1, uniform="settings_col")
        grid_frame.grid_columnconfigure(1, weight=1, uniform="settings_col")

        # ------------------ LEFT CARD: Account Information ---------------
        info_outer, info_inner = create_card(grid_frame, padding=20)
        info_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        info_title = ttk.Label(
            info_inner,
            text="Profile Information",
            style="CardHeading.TLabel",
        )
        info_title.pack(anchor="w", pady=(0, 14))

        self._create_field_display(info_inner, "Username", self.username)
        self._create_field_display(info_inner, "Account Created", self.created_at)
        self._create_field_display(info_inner, "Encryption", "PBKDF2-HMAC-SHA256")
        self._create_field_display(
            info_inner, "Security Protection", f"Lockout Policy (Max {MAX_FAILED_ATTEMPTS} attempts)"
        )

        # Log out action inside settings
        logout_btn = ttk.Button(
            info_inner,
            text="Log Out from Account",
            style="Danger.TButton",
            command=self._handle_logout,
            cursor="hand2",
        )
        logout_btn.pack(anchor="w", pady=(24, 0))

        # ------------------ RIGHT CARD: Change Password ------------------
        pass_outer, pass_inner = create_card(grid_frame, padding=20)
        pass_outer.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        pass_title = ttk.Label(
            pass_inner,
            text="Change Password",
            style="CardHeading.TLabel",
        )
        pass_title.pack(anchor="w", pady=(0, 10))

        self.banner = MessageBanner(pass_inner)

        self.current_pass_helper = PasswordEntryHelper(
            pass_inner,
            label_text="Current Password",
            placeholder="Enter current password",
        )

        self.new_pass_helper = PasswordEntryHelper(
            pass_inner,
            label_text="New Password",
            placeholder="Enter new strong password",
        )

        self.confirm_new_helper = PasswordEntryHelper(
            pass_inner,
            label_text="Confirm New Password",
            placeholder="Re-enter new password",
        )

        update_btn = ttk.Button(
            pass_inner,
            text="Update Password",
            style="Primary.TButton",
            command=self._handle_update_password,
            cursor="hand2",
        )
        update_btn.pack(fill="x", pady=(8, 0))

    def _create_field_display(self, parent: tk.Widget, label_text: str, val_text: str) -> None:
        """Helper to render a clean field block."""
        block = ttk.Frame(parent, style="Card.TFrame")
        block.pack(fill="x", pady=(0, 10))

        lbl = ttk.Label(
            block,
            text=label_text,
            style="CardSubtitle.TLabel",
        )
        lbl.pack(anchor="w")

        val = ttk.Label(
            block,
            text=val_text,
            style="Card.TLabel",
            font=FONT_LABEL,
        )
        val.pack(anchor="w", pady=(2, 0))

    def _handle_update_password(self) -> None:
        """Placeholder for updating password in Phase 5."""
        self.banner.show_info(
            "Settings UI Ready: Password update logic will connect in Phase 5."
        )

    def _goto_dashboard(self) -> None:
        """Navigates back to Dashboard screen."""
        from ui.screens.dashboard import DashboardScreen
        self.app.show_screen(DashboardScreen)

    def _handle_logout(self) -> None:
        """Logs out and routes to Login screen."""
        self.app.session = {
            "user_id": None,
            "username": None,
            "previous_login_at": None,
            "session_started_at": None,
        }
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
