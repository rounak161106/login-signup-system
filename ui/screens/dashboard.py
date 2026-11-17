"""Keystone overview — a command-console dashboard backed by live account data."""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from activity_service import format_local_timestamp
from config import LOCKOUT_DURATION_MINUTES, MAX_FAILED_ATTEMPTS
from ui.components import (
    build_workspace_shell, create_card, create_hairline, create_key_value_row,
    create_metric_tile, create_page_header, create_status_pill,
    draw_security_art, make_button, make_label,
)
from ui.theme import (
    COLOR_ACCENT, COLOR_CANVAS, COLOR_DARK, COLOR_DARK_LINE,
    COLOR_INK, COLOR_SEMANTIC_GREEN, COLOR_SEMANTIC_RED,
    COLOR_SLATE_MUTED, COLOR_SURFACE,
)

if TYPE_CHECKING:
    from ui.app import App


class DashboardScreen(ttk.Frame):
    """A visual overview of session identity and account protection."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._load_account_data()
        self._build_ui()

    def _load_account_data(self):
        self.user_id = self.app.session.get("user_id")
        self.username = self.app.session.get("username") or "Account"
        self.created_raw = self.app.session.get("created_at")
        self.previous_raw = self.app.session.get("previous_login_at")
        self.is_active = self.app.session.get("is_active")
        self.failed_attempts = 0
        self.recent_event = "No activity has been recorded yet"
        self.recent_event_time = "—"
        self.recent_event_type = "—"
        if self.user_id:
            try:
                from auth_service import get_user_profile
                from activity_service import get_user_activity
                db_path = getattr(self.app, "db_path", None)
                profile = get_user_profile(self.user_id, db_path=db_path)
                if profile:
                    self.username = profile.get("username") or self.username
                    self.created_raw = profile.get("created_at") or self.created_raw
                    self.is_active = profile.get("is_active", self.is_active)
                    self.failed_attempts = int(profile.get("failed_attempts", 0) or 0)
                records = get_user_activity(self.user_id, limit=1, db_path=db_path)
                if records:
                    record = records[0]
                    self.recent_event = record.get("description") or record.get("event_type", "Security event")
                    self.recent_event_type = record.get("event_type", "—")
                    self.recent_event_time = record.get("occurred_at_local") or format_local_timestamp(record.get("occurred_at"))
            except Exception:
                # Keep the dashboard usable if the latest activity lookup is unavailable.
                pass

        self.created_at = format_local_timestamp(self.created_raw) if self.created_raw else "—"
        if self.previous_raw and self.previous_raw != "—":
            self.previous_login = format_local_timestamp(self.previous_raw)
        else:
            self.previous_login = "First sign-in / no previous record"
        self.session_active = bool(self.user_id and self.app.is_authenticated())
        self.status_text = "Active" if self.is_active in (1, True) else "Inactive"
        self.status_color = COLOR_SEMANTIC_GREEN if self.is_active in (1, True) else COLOR_SEMANTIC_RED

    def _build_ui(self):
        _, _, _, content = build_workspace_shell(
            self, self.app, active="overview", username=self.username
        )
        create_page_header(
            content, "01 / Command overview", f"Good to see you, {self.username}.",
            "A live view of your local identity, current session, and account protection.",
        )

        # Hero panel: one distinctive visual anchor instead of a generic greeting card.
        hero = tk.Frame(content, bg=COLOR_DARK, height=172)
        hero.pack(fill="x", pady=(0, 14))
        hero.pack_propagate(False)
        hero_left = tk.Frame(hero, bg=COLOR_DARK)
        hero_left.pack(side="left", fill="both", expand=True, padx=22, pady=19)
        make_label(hero_left, "CURRENT SESSION   /   LOCAL NODE 01", size=7,
                   color=COLOR_ACCENT, bg=COLOR_DARK, weight="bold",
                   family="Consolas").pack(anchor="w")
        make_label(hero_left, "Your space is\nready.", size=24, color="#F3F2E8",
                   bg=COLOR_DARK, weight="bold").pack(anchor="w", pady=(7, 2))
        make_label(hero_left, "Credentials verified • Session held in memory",
                   size=8, color="#AAB4A5", bg=COLOR_DARK).pack(anchor="w", pady=(3, 0))
        hero_right = tk.Frame(hero, bg=COLOR_DARK, width=185)
        hero_right.pack(side="right", fill="y")
        hero_right.pack_propagate(False)
        art = tk.Canvas(hero_right, bg=COLOR_DARK, highlightthickness=0, bd=0)
        art.pack(fill="both", expand=True)
        art.bind("<Configure>", lambda _e: draw_security_art(art), add="+")

        metrics = tk.Frame(content, bg=COLOR_CANVAS)
        metrics.pack(fill="x", pady=(0, 14))
        for col in range(3):
            metrics.grid_columnconfigure(col, weight=1, uniform="metric")
        tiles = [
            create_metric_tile(metrics, "Member since", self.created_at.split(",")[0],
                               "Local account creation date"),
            create_metric_tile(metrics, "Failed attempts", f"{self.failed_attempts} / {MAX_FAILED_ATTEMPTS}",
                               "Recorded by the account guard", accent=True),
            create_metric_tile(metrics, "Session state", "ACTIVE" if self.session_active else "OFFLINE",
                               "In-memory authenticated session"),
        ]
        self.metric_tiles = tiles
        for idx, tile in enumerate(tiles):
            tile.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 6, 0 if idx == 2 else 6))

        def layout_metrics(event):
            compact = event.width < 640
            if compact:
                # Clear the three-column uniform group; otherwise Tk keeps an
                # invisible third column and wastes a full card-width of space.
                metrics.grid_columnconfigure(0, weight=1, uniform="compact_metric")
                metrics.grid_columnconfigure(1, weight=1, uniform="compact_metric")
                metrics.grid_columnconfigure(2, weight=0, minsize=0, uniform="")
                tiles[0].grid_configure(row=0, column=0, columnspan=1,
                                        padx=(0, 5), pady=(0, 6))
                tiles[1].grid_configure(row=0, column=1, columnspan=1,
                                        padx=(5, 0), pady=(0, 6))
                tiles[2].grid_configure(row=1, column=0, columnspan=2,
                                        padx=0, pady=(0, 0))
            else:
                for col in range(3):
                    metrics.grid_columnconfigure(col, weight=1, uniform="metric")
                for idx, tile in enumerate(tiles):
                    tile.grid_configure(
                        row=0, column=idx, columnspan=1,
                        padx=(0 if idx == 0 else 6, 0 if idx == 2 else 6), pady=0
                    )

        metrics.bind("<Configure>", layout_metrics, add="+")

        panels = tk.Frame(content, bg=COLOR_CANVAS)
        panels.pack(fill="x", pady=(0, 14))
        panels.grid_columnconfigure(0, weight=1, uniform="panel")
        panels.grid_columnconfigure(1, weight=1, uniform="panel")

        identity_outer, identity = create_card(panels, padding=17)
        identity_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        make_label(identity, "IDENTITY RECORD", size=7, color="#64784A",
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w")
        make_label(identity, "Account details", size=14, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w", pady=(4, 8))
        create_hairline(identity, color="#E4E4D9").pack(fill="x", pady=(0, 6))
        create_key_value_row(identity, "Username", self.username)
        create_key_value_row(identity, "Previous sign-in", self.previous_login)
        create_key_value_row(identity, "Account status", self.status_text,
                              status_color=self.status_color, has_status_dot=True,
                              is_last=True)

        guard_outer, guard = create_card(panels, padding=17, accent=True)
        guard_outer.grid(row=0, column=1, sticky="nsew", padx=(7, 0))

        def layout_panels(event):
            if event.width < 680:
                panels.grid_columnconfigure(0, weight=1)
                panels.grid_columnconfigure(1, weight=0)
                identity_outer.grid_configure(row=0, column=0, columnspan=2, padx=0, pady=(0, 8))
                guard_outer.grid_configure(row=1, column=0, columnspan=2, padx=0, pady=(0, 0))
            else:
                panels.grid_columnconfigure(0, weight=1)
                panels.grid_columnconfigure(1, weight=1)
                identity_outer.grid_configure(row=0, column=0, columnspan=1, padx=(0, 7), pady=0)
                guard_outer.grid_configure(row=0, column=1, columnspan=1, padx=(7, 0), pady=0)

        panels.bind("<Configure>", layout_panels, add="+")
        make_label(guard, "PROTECTION / 02", size=7, color="#64784A",
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w")
        make_label(guard, "Local account guard", size=14, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w", pady=(4, 8))
        create_hairline(guard, color="#E4E4D9").pack(fill="x", pady=(0, 10))
        policy = tk.Frame(guard, bg=COLOR_SURFACE)
        policy.pack(fill="x")
        make_label(policy, str(MAX_FAILED_ATTEMPTS), size=25, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold").pack(side="left")
        make_label(policy, "failed attempts\nbefore temporary lockout", size=8,
                   color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE).pack(side="left", padx=(9, 0), pady=(4, 0))
        make_label(guard, f"Lockout duration  /  {LOCKOUT_DURATION_MINUTES} minutes",
                   size=8, color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE,
                   weight="bold", family="Consolas").pack(anchor="w", pady=(10, 0))
        bar_bg = tk.Frame(guard, bg="#E5E7DD", height=5)
        bar_bg.pack(fill="x", pady=(11, 0))
        bar_bg.pack_propagate(False)
        if self.failed_attempts:
            fill = tk.Frame(bar_bg, bg="#D39A54", height=5,
                            width=max(1, int(130 * min(self.failed_attempts, MAX_FAILED_ATTEMPTS) / MAX_FAILED_ATTEMPTS)))
            fill.place(x=0, y=0, relheight=1)
        make_label(guard, f"{self.failed_attempts} of {MAX_FAILED_ATTEMPTS} recorded failed attempts",
                   size=8, color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE).pack(anchor="w", pady=(7, 0))

        recent_outer, recent = create_card(content, padding=16)
        recent_outer.pack(fill="x", pady=(0, 10))
        recent_top = tk.Frame(recent, bg=COLOR_SURFACE)
        recent_top.pack(fill="x")
        make_label(recent_top, "LATEST SECURITY EVENT", size=7,
                   color="#64784A", bg=COLOR_SURFACE, weight="bold").pack(side="left")
        create_status_pill(recent_top, "Audit trail", "neutral", bg=COLOR_SURFACE).pack(side="right")
        make_label(recent, self.recent_event, size=11, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold", wraplength=700).pack(anchor="w", pady=(10, 3))
        make_label(recent, f"{self.recent_event_type}     /     {self.recent_event_time}",
                   size=8, color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE,
                   family="Consolas").pack(anchor="w")

        actions = tk.Frame(content, bg=COLOR_CANVAS)
        actions.pack(fill="x", pady=(0, 8))
        make_button(actions, "Review activity log  ↗", self._goto_activity,
                    variant="secondary", padx=15, pady=9).pack(side="left")
        make_button(actions, "Manage account  →", self._goto_settings,
                    variant="primary", padx=15, pady=9).pack(side="left", padx=(9, 0))

    def _goto_activity(self):
        from ui.screens.activity import ActivityScreen
        self.app.show_screen(ActivityScreen)

    def _goto_settings(self):
        from ui.screens.settings import SettingsScreen
        self.app.show_screen(SettingsScreen)
