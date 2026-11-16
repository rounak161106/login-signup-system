"""
Activity Screen for Desktop Application.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Header with 'Back to Dashboard' navigation.
- Audit history table using ttk.Treeview (Event, Date & Time, Status).
- Empty state placeholder card when no logs exist.
- Clean scrollbar integration.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING
from ui.components import create_card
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


class ActivityScreen(ttk.Frame):
    """Screen 4: Login Activity and Security Audit Log interface."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        self._build_ui()

    def _build_ui(self) -> None:
        """Constructs the activity log table layout."""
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
            text="Security Activity & Audit Log",
            style="Title.TLabel",
        )
        title.pack(anchor="w")

        sub = ttk.Label(
            title_frame,
            text="Records of authentication events, failed attempts, and password changes.",
            style="Subtitle.TLabel",
        )
        sub.pack(anchor="w", pady=(2, 0))

        # 2. Main Card Container
        card_outer, card_inner = create_card(container, padding=16)
        card_outer.pack(fill="both", expand=True)

        # 3. Treeview Table Container with Scrollbar
        table_frame = ttk.Frame(card_inner, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True)

        columns = ("event", "timestamp", "status")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        self.tree.heading("event", text="Event Type", anchor="w")
        self.tree.heading("timestamp", text="Date & Time (UTC)", anchor="w")
        self.tree.heading("status", text="Security Status", anchor="w")

        self.tree.column("event", width=200, minwidth=140, anchor="w")
        self.tree.column("timestamp", width=240, minwidth=160, anchor="w")
        self.tree.column("status", width=180, minwidth=120, anchor="w")

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 4. Empty State Placeholder (will be conditionally toggled)
        self.empty_frame = ttk.Frame(card_inner, style="Card.TFrame")
        empty_icon = ttk.Label(
            self.empty_frame,
            text="📋",
            font=("Segoe UI", 32),
            background=COLOR_CARD,
        )
        empty_icon.pack(pady=(20, 8))

        empty_label = ttk.Label(
            self.empty_frame,
            text="No Activity Records Found",
            style="CardHeading.TLabel",
        )
        empty_label.pack(pady=(0, 4))

        empty_sub = ttk.Label(
            self.empty_frame,
            text="Real authentication activity from the SQLite database will appear here in Phase 5.",
            style="CardSubtitle.TLabel",
        )
        empty_sub.pack(pady=(0, 20))

        # Initial Phase 2 State: Display sample demonstration row or empty state
        self._populate_initial_view()

    def _populate_initial_view(self) -> None:
        """In Phase 2, shows the empty state placeholder as required."""
        # Unpack table, show clean empty state
        self.tree.pack_forget()
        self.empty_frame.pack(fill="both", expand=True, pady=40)

    def _goto_dashboard(self) -> None:
        """Navigates back to Dashboard screen."""
        from ui.screens.dashboard import DashboardScreen
        self.app.show_screen(DashboardScreen)
