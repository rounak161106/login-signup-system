"""
Dashboard Screen for Desktop Application.
Editorial / Swiss-Inspired Desktop Utility theme.

Provides:
- Canonical System Masthead with user indicator and Sign Out action.
- Typographic page header with clear architectural grounding.
- Two structured status cards:
  1. ACCOUNT IDENTITY: Username, member since, previous login, session state.
  2. ACCOUNT PROTECTION: Real status, failed attempts, lockout policy.
- Grounded RECENT ACTIVITY section with latest security event and local timestamp.
- Direct navigation to Activity History and Account Settings screens.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional
from activity_service import format_local_timestamp
from config import LOCKOUT_DURATION_MINUTES, MAX_FAILED_ATTEMPTS
from ui.components import create_card, create_hairline, create_key_value_row, create_masthead
from ui.theme import (
    COLOR_CANVAS,
    COLOR_CHARCOAL,
    COLOR_FOCUS_RING,
    COLOR_HAIRLINE,
    COLOR_INDIGO,
    COLOR_INK,
    COLOR_PANEL_ALT,
    COLOR_SEMANTIC_AMBER,
    COLOR_SEMANTIC_GREEN,
    COLOR_SEMANTIC_RED,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SURFACE,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_DISPLAY_2,
    FONT_EYEBROW,
    FONT_FIELD_LABEL,
    FONT_SECTION,
)

if TYPE_CHECKING:
    from ui.app import App


class DashboardScreen(ttk.Frame):
    """Screen 3: User Dashboard interface (Editorial Layout)."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        # 1. Session data extraction and live profile synchronization
        user_id = self.app.session.get("user_id")
        self.has_session = bool(user_id or self.app.session.get("username"))

        raw_username = self.app.session.get("username")
        raw_created = self.app.session.get("created_at")
        is_active = self.app.session.get("is_active")
        failed_count = self.app.session.get("failed_attempts", 0 if self.has_session else None)

        # Retrieve live profile and recent activity from service layer if user_id is present
        if user_id:
            try:
                from auth_service import get_user_profile
                from activity_service import get_user_activity
                db_p = getattr(self.app, "db_path", None)
                profile = get_user_profile(user_id, db_path=db_p)
                if profile:
                    raw_username = profile["username"]
                    raw_created = profile["created_at"]
                    is_active = profile["is_active"]
                    failed_count = profile["failed_attempts"]
                activities = get_user_activity(user_id, limit=1, db_path=db_p)
                if activities:
                    self.recent_event = activities[0]["description"]
                    self.recent_event_time = activities[0]["occurred_at_local"]
                else:
                    self.recent_event = "—"
                    self.recent_event_time = "—"
            except Exception:
                self.recent_event = self.app.session.get("recent_event") or "—"
                raw_recent_time = self.app.session.get("recent_event_time")
                self.recent_event_time = format_local_timestamp(raw_recent_time) if raw_recent_time else "—"
        else:
            self.recent_event = self.app.session.get("recent_event") or "—"
            raw_recent_time = self.app.session.get("recent_event_time")
            self.recent_event_time = format_local_timestamp(raw_recent_time) if raw_recent_time else "—"

        self.username = raw_username if raw_username else "—"
        self.created_at = format_local_timestamp(raw_created) if raw_created else "—"

        # Previous login handling: "No previous sign-in" for first login, else formatted timestamp
        raw_prev_login = self.app.session.get("previous_login_at")
        if self.has_session:
            if raw_prev_login and raw_prev_login != "—":
                self.prev_login = format_local_timestamp(raw_prev_login)
            else:
                self.prev_login = "No previous sign-in"
        else:
            self.prev_login = "—"

        # Account status (genuine session data or neutral placeholder)
        if is_active is not None:
            self.account_status = "Active" if is_active == 1 else "Locked / Inactive"
            self.status_color = COLOR_SEMANTIC_GREEN if is_active == 1 else COLOR_SEMANTIC_RED
        else:
            self.account_status = "—"
            self.status_color = COLOR_SLATE_MUTED

        # Failed attempt count
        if failed_count is not None:
            self.failed_attempts_str = f"{failed_count} recorded"
        else:
            self.failed_attempts_str = "—"

        self._build_ui()

    def _build_ui(self) -> None:
        """Constructs the editorial dashboard layout."""
        # =============================================================
        # 1. SYSTEM MASTHEAD & WORKSPACE BAR (Height: 52px, Hairline bottom)
        # =============================================================
        self.masthead = create_masthead(
            self,
            title="LOGIN AND SIGNUP SYSTEM",
            eyebrow="ACCOUNT CONSOLE / 03",
            username=self.username if self.has_session else None,
            nav_links=[
                ("Activity Log →", self._goto_activity),
                ("Settings →", self._goto_settings),
            ],
            on_logout=self._handle_logout,
        )

        # =============================================================
        # 2. MAIN CONTENT CANVAS (Responsive padding)
        # =============================================================
        self.canvas_frame = tk.Frame(self, bg=COLOR_CANVAS)
        self.canvas_frame.pack(fill="both", expand=True, padx=28, pady=(16, 20))

        # 2A. Page Header
        header_frame = tk.Frame(self.canvas_frame, bg=COLOR_CANVAS)
        header_frame.pack(fill="x", pady=(0, 14))

        eyebrow_lbl = tk.Label(
            header_frame,
            text="WORKSPACE OVERVIEW",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        eyebrow_lbl.pack(anchor="w")

        title_lbl = tk.Label(
            header_frame,
            text="Account Overview.",
            font=FONT_DISPLAY_2,
            fg=COLOR_INK,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        title_lbl.pack(anchor="w", pady=(1, 2))

        sub_text = (
            f"Authenticated session for {self.username}. System credentials and protection status."
            if self.has_session
            else "Account overview, security protection policy, and recent authentication activity."
        )
        sub_lbl = tk.Label(
            header_frame,
            text=sub_text,
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        sub_lbl.pack(anchor="w")

        create_hairline(header_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(8, 0))

        # 2B. Two Structured Status Cards (Left: Identity, Right: Protection)
        self.cards_grid = tk.Frame(self.canvas_frame, bg=COLOR_CANVAS)
        self.cards_grid.pack(fill="x", pady=(0, 14))
        self.cards_grid.grid_columnconfigure(0, weight=1, uniform="dash_col")
        self.cards_grid.grid_columnconfigure(1, weight=1, uniform="dash_col")

        # ------------------ LEFT CARD: Account Identity ------------------
        left_outer, left_inner = create_card(self.cards_grid, padding=18)
        left_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        left_eyebrow = tk.Label(
            left_inner,
            text="01 — ACCOUNT IDENTITY",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        left_eyebrow.pack(anchor="w")

        left_heading = tk.Label(
            left_inner,
            text="User Profile",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        left_heading.pack(anchor="w", pady=(1, 6))

        create_hairline(left_inner, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 4))

        create_key_value_row(left_inner, "Username", self.username)
        create_key_value_row(left_inner, "Member Since", self.created_at)
        create_key_value_row(left_inner, "Previous Login", self.prev_login)
        session_text = "Active Local Session" if self.has_session else "No Active Session"
        create_key_value_row(
            left_inner,
            "Session State",
            session_text,
            status_color=COLOR_SEMANTIC_GREEN if self.has_session else COLOR_SLATE_MUTED,
            has_status_dot=self.has_session,
            is_last=True,
        )

        settings_btn = tk.Button(
            left_inner,
            text="Manage Account Settings  →",
            font=FONT_FIELD_LABEL,
            fg=COLOR_INDIGO,
            bg=COLOR_SURFACE,
            activebackground=COLOR_CANVAS,
            activeforeground=COLOR_INDIGO,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._goto_settings,
            anchor="w",
            padx=0,
            pady=4,
        )
        settings_btn.pack(anchor="w", pady=(10, 0))

        # ------------------ RIGHT CARD: Account Protection ---------------
        right_outer, right_inner = create_card(self.cards_grid, padding=18)
        right_outer.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        right_eyebrow = tk.Label(
            right_inner,
            text="02 — ACCOUNT PROTECTION",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        right_eyebrow.pack(anchor="w")

        right_heading = tk.Label(
            right_inner,
            text="Security Status",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        right_heading.pack(anchor="w", pady=(1, 6))

        create_hairline(right_inner, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 4))

        create_key_value_row(
            right_inner,
            "Account Status",
            self.account_status,
            status_color=self.status_color,
            has_status_dot=(self.account_status != "—"),
        )
        create_key_value_row(
            right_inner,
            "Protection Policy",
            f"Lockout after {MAX_FAILED_ATTEMPTS} failed attempts",
        )
        create_key_value_row(
            right_inner,
            "Lockout Duration",
            f"{LOCKOUT_DURATION_MINUTES} minutes temporary lock",
        )
        create_key_value_row(
            right_inner,
            "Failed Attempts",
            self.failed_attempts_str,
            is_last=True,
        )

        activity_btn = tk.Button(
            right_inner,
            text="View Full Activity Log  →",
            font=FONT_FIELD_LABEL,
            fg=COLOR_INDIGO,
            bg=COLOR_SURFACE,
            activebackground=COLOR_CANVAS,
            activeforeground=COLOR_INDIGO,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._goto_activity,
            anchor="w",
            padx=0,
            pady=4,
        )
        activity_btn.pack(anchor="w", pady=(10, 0))

        # 2C. Section C: RECENT ACTIVITY (Grounded Strip Card)
        recent_outer, recent_inner = create_card(self.canvas_frame, padding=16)
        recent_outer.pack(fill="x", pady=(0, 0))

        recent_eyebrow = tk.Label(
            recent_inner,
            text="03 — RECENT SECURITY EVENT",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        recent_eyebrow.pack(anchor="w")

        recent_header_row = tk.Frame(recent_inner, bg=COLOR_SURFACE)
        recent_header_row.pack(fill="x", pady=(2, 6))

        if self.recent_event != "—":
            event_badge = tk.Label(
                recent_header_row,
                text=self.recent_event,
                font=FONT_EYEBROW,
                fg=COLOR_INDIGO,
                bg="#EEF2FF",
                padx=8,
                pady=2,
            )
            event_badge.pack(side="left", padx=(0, 10))

            event_time_lbl = tk.Label(
                recent_header_row,
                text=f"Recorded at: {self.recent_event_time}",
                font=FONT_BODY,
                fg=COLOR_SLATE_MUTED,
                bg=COLOR_SURFACE,
            )
            event_time_lbl.pack(side="left")
        else:
            neutral_lbl = tk.Label(
                recent_header_row,
                text="No security events recorded for this session yet.",
                font=FONT_BODY,
                fg=COLOR_SLATE_MUTED,
                bg=COLOR_SURFACE,
            )
            neutral_lbl.pack(side="left")

        recent_footer = tk.Label(
            recent_inner,
            text="All authentication attempts and security state transitions are logged locally.",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_LIGHT,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        recent_footer.pack(anchor="w")

    def _goto_activity(self) -> None:
        """Navigates to Activity screen."""
        from ui.screens.activity import ActivityScreen
        self.app.show_screen(ActivityScreen)

    def _goto_settings(self) -> None:
        """Navigates to Settings screen."""
        from ui.screens.settings import SettingsScreen
        self.app.show_screen(SettingsScreen)

    def _handle_logout(self) -> None:
        """Logs out user and routes back to Login screen."""
        self.app.clear_session()
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
