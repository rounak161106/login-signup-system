"""
Dashboard Screen for Desktop Application.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Top navigation bar with user indicator and Logout.
- Personalized welcome header.
- Account overview card (Username, status, creation date, previous login).
- Security overview and activity summary card.
- Clean navigation to Activity History and Account Settings screens.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING
from config import LOCKOUT_DURATION_MINUTES, MAX_FAILED_ATTEMPTS
from ui.components import create_card
from ui.theme import (
    COLOR_BG,
    COLOR_CARD,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    COLOR_TEXT_HEADING,
    COLOR_TEXT_MUTED,
    FONT_CARD_TITLE,
    FONT_HEADING,
    FONT_LABEL,
    FONT_SMALL,
    FONT_TITLE,
)

if TYPE_CHECKING:
    from ui.app import App


class DashboardScreen(ttk.Frame):
    """Screen 3: User Dashboard interface."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        # Session data or neutral placeholders
        raw_username = self.app.session.get("username")
        self.has_session = bool(raw_username)
        self.username = raw_username if raw_username else "—"
        self.created_at = self.app.session.get("created_at") or "—"
        self.prev_login = self.app.session.get("previous_login_at") or "—"

        # Account status (only genuine if authenticated session provides it)
        is_active = self.app.session.get("is_active")
        if is_active is not None:
            self.account_status = "Active" if is_active else "Locked / Inactive"
        else:
            self.account_status = "—"

        # Security metrics from session or neutral placeholders
        failed_count = self.app.session.get("failed_attempts")
        self.failed_attempts_str = str(failed_count) if failed_count is not None else "—"
        self.recent_event = self.app.session.get("recent_event") or "—"

        self._build_ui()

    def _build_ui(self) -> None:
        """Constructs the dashboard layout."""
        # Main vertical container with outer padding
        container = ttk.Frame(self, style="TFrame")
        container.pack(fill="both", expand=True, padx=32, pady=24)

        # 1. Top Navigation Bar
        top_bar = ttk.Frame(container, style="TFrame")
        top_bar.pack(fill="x", pady=(0, 20))

        # Brand / App Identity
        brand_label = ttk.Label(
            top_bar,
            text="CSM 216 • SECURITY PORTAL",
            style="BrandBadge.TLabel",
        )
        brand_label.pack(side="left")

        # Right side actions: User badge and Logout
        right_actions = ttk.Frame(top_bar, style="TFrame")
        right_actions.pack(side="right")

        badge_text = f"👤 {self.username}" if self.has_session else "👤 Guest"
        user_badge = ttk.Label(
            right_actions,
            text=badge_text,
            font=FONT_LABEL,
            foreground=COLOR_PRIMARY,
        )
        user_badge.pack(side="left", padx=(0, 12))

        logout_btn = ttk.Button(
            right_actions,
            text="Log Out",
            style="Danger.TButton",
            command=self._handle_logout,
            cursor="hand2",
        )
        logout_btn.pack(side="left")

        # 2. Welcome Banner
        header_frame = ttk.Frame(container, style="TFrame")
        header_frame.pack(fill="x", pady=(0, 20))

        welcome_text = (
            f"Welcome back, {self.username}!"
            if self.has_session
            else "Welcome to Dashboard"
        )
        welcome_title = ttk.Label(
            header_frame,
            text=welcome_text,
            style="Title.TLabel",
        )
        welcome_title.pack(anchor="w")

        welcome_sub = ttk.Label(
            header_frame,
            text="Here is your account security status and recent activity overview.",
            style="Subtitle.TLabel",
        )
        welcome_sub.pack(anchor="w", pady=(4, 0))

        # 3. Two-Column Dashboard Card Layout
        cards_grid = ttk.Frame(container, style="TFrame")
        cards_grid.pack(fill="both", expand=True)
        cards_grid.grid_columnconfigure(0, weight=1, uniform="group1")
        cards_grid.grid_columnconfigure(1, weight=1, uniform="group1")

        # ------------------ LEFT CARD: Account Overview ------------------
        left_outer, left_inner = create_card(cards_grid, padding=20)
        left_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        acc_title = ttk.Label(
            left_inner,
            text="Account Information",
            style="CardHeading.TLabel",
        )
        acc_title.pack(anchor="w", pady=(0, 12))

        self._create_info_row(left_inner, "Username:", self.username)
        self._create_info_row(left_inner, "Account Status:", self.account_status)
        self._create_info_row(left_inner, "Account Created:", self.created_at)
        self._create_info_row(left_inner, "Previous Login:", self.prev_login)

        # Quick settings button
        settings_btn = ttk.Button(
            left_inner,
            text="Manage Account Settings →",
            style="Secondary.TButton",
            command=self._goto_settings,
            cursor="hand2",
        )
        settings_btn.pack(anchor="w", pady=(16, 0))

        # ------------------ RIGHT CARD: Security & Activity Overview -----
        right_outer, right_inner = create_card(cards_grid, padding=20)
        right_outer.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        sec_title = ttk.Label(
            right_inner,
            text="Security & Protection",
            style="CardHeading.TLabel",
        )
        sec_title.pack(anchor="w", pady=(0, 12))

        policy_str = f"Max {MAX_FAILED_ATTEMPTS} Attempts ({LOCKOUT_DURATION_MINUTES} min lock)"
        self._create_info_row(right_inner, "Lockout Policy:", policy_str)
        self._create_info_row(right_inner, "Password Encryption:", "PBKDF2-HMAC-SHA256 (600k)")
        self._create_info_row(right_inner, "Failed Attempts:", self.failed_attempts_str)
        self._create_info_row(right_inner, "Recent Activity:", self.recent_event)

        # Quick activity button
        activity_btn = ttk.Button(
            right_inner,
            text="View Full Activity Log →",
            style="Primary.TButton",
            command=self._goto_activity,
            cursor="hand2",
        )
        activity_btn.pack(anchor="w", pady=(16, 0))

    def _create_info_row(self, parent: tk.Widget, label_text: str, value_text: str) -> None:
        """Helper to render a clean key-value row inside a card."""
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)

        lbl = ttk.Label(
            row,
            text=label_text,
            style="FieldLabel.TLabel",
            width=18,
        )
        lbl.pack(side="left")

        val = ttk.Label(
            row,
            text=value_text,
            style="Card.TLabel",
        )
        val.pack(side="left")

    def _goto_activity(self) -> None:
        """Navigates to Activity screen."""
        from ui.screens.activity import ActivityScreen
        self.app.show_screen(ActivityScreen)

    def _goto_settings(self) -> None:
        """Navigates to Settings screen."""
        from ui.screens.settings import SettingsScreen
        self.app.show_screen(SettingsScreen)

    def _handle_logout(self) -> None:
        """Logs out user and returns to Login screen."""
        self.app.session = {
            "user_id": None,
            "username": None,
            "previous_login_at": None,
            "session_started_at": None,
        }
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
