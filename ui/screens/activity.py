"""
Activity Screen for Desktop Application.
Editorial / Swiss-Inspired Desktop Utility theme.

Provides:
- Canonical System Masthead with 'Back to Overview' navigation and Sign Out.
- Typographic header with chronological audit trail subtitle.
- Styled ttk.Treeview table (Event Type, Date & Time (Local), Status / Description).
- Alternating row styling (#FFFFFF and #F8FAFC) with seamless vertical scrollbar.
- Dignified typographic empty state (No Activity History) without emojis.
- Timezone-aware local formatting of stored UTC event timestamps.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Any, Dict, List, Optional
from activity_service import (
    EVENT_DESCRIPTIONS,
    format_local_timestamp,
    get_event_description,
    get_user_activity,
)
from ui.components import create_card, create_hairline, create_masthead
from ui.theme import (
    COLOR_CANVAS,
    COLOR_CHARCOAL,
    COLOR_FOCUS_RING,
    COLOR_HAIRLINE,
    COLOR_INDIGO,
    COLOR_INDIGO_TINT,
    COLOR_INK,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SURFACE,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_CAPTION,
    FONT_DISPLAY_2,
    FONT_EYEBROW,
    FONT_FIELD_LABEL,
    FONT_SECTION,
)

if TYPE_CHECKING:
    from ui.app import App


class ActivityScreen(ttk.Frame):
    """Screen 4: Login Activity and Security Audit Log interface (Editorial Layout)."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        raw_username = self.app.session.get("username")
        self.has_session = bool(raw_username)
        self.username = raw_username if raw_username else "—"
        self.user_id = self.app.session.get("user_id")

        self._build_ui()

        # Query database if authenticated user exists, otherwise display clean empty state
        if self.user_id:
            try:
                records = get_user_activity(self.user_id)
                self.populate_records(records)
            except Exception:
                self.populate_records([])
        else:
            self.populate_records([])

    def _build_ui(self) -> None:
        """Constructs the activity log table layout."""
        # =============================================================
        # 1. SYSTEM MASTHEAD & NAVIGATION (Height: 52px, Hairline bottom)
        # =============================================================
        self.masthead = create_masthead(
            self,
            title="LOGIN AND SIGNUP SYSTEM",
            eyebrow="SECURITY AUDIT / 04",
            username=self.username if self.has_session else None,
            back_text="← Back to Overview",
            on_back=self._goto_dashboard,
            nav_links=[
                ("Settings →", self._goto_settings),
            ],
            on_logout=self._handle_logout,
        )

        # =============================================================
        # 2. MAIN CONTENT CANVAS
        # =============================================================
        self.canvas_frame = tk.Frame(self, bg=COLOR_CANVAS)
        self.canvas_frame.pack(fill="both", expand=True, padx=28, pady=(16, 20))

        # 2A. Page Header
        header_frame = tk.Frame(self.canvas_frame, bg=COLOR_CANVAS)
        header_frame.pack(fill="x", pady=(0, 14))

        eyebrow_lbl = tk.Label(
            header_frame,
            text="CHRONOLOGICAL AUDIT TRAIL",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        eyebrow_lbl.pack(anchor="w")

        title_lbl = tk.Label(
            header_frame,
            text="Activity History.",
            font=FONT_DISPLAY_2,
            fg=COLOR_INK,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        title_lbl.pack(anchor="w", pady=(1, 2))

        sub_lbl = tk.Label(
            header_frame,
            text="Chronological record of authentication attempts, lockout states, and credential changes.",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        sub_lbl.pack(anchor="w")

        create_hairline(header_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(8, 0))

        # 2B. Main Card Container for Table / Empty State
        self.card_outer, self.card_inner = create_card(self.canvas_frame, padding=0)
        self.card_outer.pack(fill="both", expand=True, pady=(0, 10))

        # 2C. Treeview Table Container with Scrollbar
        self.table_frame = tk.Frame(self.card_inner, bg=COLOR_SURFACE)

        columns = ("event", "timestamp", "status")
        self.tree = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        self.tree.heading("event", text="Event Type", anchor="w")
        self.tree.heading("timestamp", text="Date & Time (Local)", anchor="w")
        self.tree.heading("status", text="Description / Status", anchor="w")

        self.tree.column("event", width=180, minwidth=140, anchor="w")
        self.tree.column("timestamp", width=220, minwidth=180, anchor="w")
        self.tree.column("status", width=280, minwidth=200, anchor="w")

        # Alternating row tag colors
        self.tree.tag_configure("row_even", background="#FFFFFF")
        self.tree.tag_configure("row_odd", background="#F8FAFC")

        scrollbar = ttk.Scrollbar(
            self.table_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 2D. Dignified Typographic Empty State (No emojis)
        self.empty_frame = tk.Frame(self.card_inner, bg=COLOR_SURFACE)

        badge_box = tk.Frame(
            self.empty_frame,
            bg=COLOR_INDIGO_TINT,
            highlightthickness=1,
            highlightbackground="#C7D2FE",
        )
        badge_box.pack(pady=(40, 12))

        empty_badge = tk.Label(
            badge_box,
            text="AUDIT LOG EMPTY",
            font=FONT_EYEBROW,
            fg=COLOR_INDIGO,
            bg=COLOR_INDIGO_TINT,
            padx=10,
            pady=4,
        )
        empty_badge.pack()

        empty_title = tk.Label(
            self.empty_frame,
            text="No Activity History",
            font=FONT_DISPLAY_2,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
        )
        empty_title.pack(pady=(0, 6))

        empty_desc = tk.Label(
            self.empty_frame,
            text="No authentication events have been recorded for this account yet.",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
        )
        empty_desc.pack(pady=(0, 40))

        # 2E. Footer Note
        self.footer_lbl = tk.Label(
            self.canvas_frame,
            text="Timestamps are stored in UTC and displayed in your system's local timezone.",
            font=FONT_CAPTION,
            fg=COLOR_SLATE_LIGHT,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        self.footer_lbl.pack(anchor="w")

    def populate_records(self, records: List[Any]) -> None:
        """
        Populates the Treeview with activity records or toggles empty state.
        Accepts list of dictionaries or tuples.
        """
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not records:
            # Display clean empty state
            self.table_frame.pack_forget()
            self.empty_frame.pack(fill="both", expand=True)
            return

        # Display table with alternating rows
        self.empty_frame.pack_forget()
        self.table_frame.pack(fill="both", expand=True)

        for idx, rec in enumerate(records):
            tag = "row_even" if idx % 2 == 0 else "row_odd"

            if isinstance(rec, dict):
                evt = rec.get("event_type") or rec.get("event", "—")
                raw_time = rec.get("occurred_at_local") or rec.get("timestamp") or rec.get("occurred_at", "—")
                time_str = format_local_timestamp(raw_time) if ("T" in str(raw_time) or "Z" in str(raw_time)) else str(raw_time)
                desc = rec.get("description") or rec.get("status") or get_event_description(evt)
            elif isinstance(rec, (list, tuple)) and len(rec) >= 3:
                evt = str(rec[0])
                time_str = format_local_timestamp(str(rec[1]))
                desc = str(rec[2])
            else:
                evt = str(rec)
                time_str = "—"
                desc = get_event_description(evt)

            self.tree.insert(
                "",
                "end",
                values=(evt, time_str, desc),
                tags=(tag,),
            )

    def _goto_dashboard(self) -> None:
        """Navigates back to Dashboard screen."""
        from ui.screens.dashboard import DashboardScreen
        self.app.show_screen(DashboardScreen)

    def _goto_settings(self) -> None:
        """Navigates to Settings screen."""
        from ui.screens.settings import SettingsScreen
        self.app.show_screen(SettingsScreen)

    def _handle_logout(self) -> None:
        """Logs out user and routes back to Login screen."""
        self.app.session = {
            "user_id": None,
            "username": None,
            "previous_login_at": None,
            "session_started_at": None,
        }
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
