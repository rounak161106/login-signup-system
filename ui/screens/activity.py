"""Keystone activity log — searchable, filterable local security audit trail."""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Any, Dict, List

from activity_service import format_local_timestamp, get_event_description, get_user_activity
from ui.components import (
    build_workspace_shell, create_card, create_hairline, create_metric_tile,
    create_page_header, make_button, make_label,
)
from ui.theme import (
    COLOR_CANVAS, COLOR_INK, COLOR_ROW_ALT, COLOR_SEMANTIC_GREEN,
    COLOR_SEMANTIC_RED, COLOR_SLATE_MUTED, COLOR_SURFACE,
)

if TYPE_CHECKING:
    from ui.app import App


class ActivityScreen(ttk.Frame):
    """Chronological view of real authentication and credential events."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.username = self.app.session.get("username") or "Account"
        self.user_id = self.app.session.get("user_id")
        self.records: List[Dict[str, Any]] = []
        self.filtered_records: List[Dict[str, Any]] = []
        self._build_ui()
        self._load_records()

    def _build_ui(self):
        _, _, _, content = build_workspace_shell(
            self, self.app, active="activity", username=self.username
        )
        create_page_header(
            content, "02 / Audit trail", "Security, in sequence.",
            "A local record of sign-ins, rejected credentials, lockouts, and password updates.",
        )

        self.metrics = tk.Frame(content, bg=COLOR_CANVAS)
        self.metrics.pack(fill="x", pady=(0, 15))
        for col in range(3):
            self.metrics.grid_columnconfigure(col, weight=1, uniform="activity_metric")
        self.metric_tiles = []
        for idx, spec in enumerate((
            ("TOTAL EVENTS", "0", "Recorded for this account"),
            ("SUCCESSFUL ACCESS", "0", "Completed sign-ins"),
            ("SECURITY EVENTS", "0", "Failed attempts and lockouts"),
        )):
            tile = create_metric_tile(self.metrics, *spec, accent=(idx == 1))
            tile.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 6, 0 if idx == 2 else 6))
            self.metric_tiles.append(tile)

        def layout_metrics(event):
            compact = event.width < 630
            if compact:
                self.metrics.grid_columnconfigure(0, weight=1, uniform="compact_activity_metric")
                self.metrics.grid_columnconfigure(1, weight=1, uniform="compact_activity_metric")
                self.metrics.grid_columnconfigure(2, weight=0, minsize=0, uniform="")
                self.metric_tiles[0].grid_configure(
                    row=0, column=0, columnspan=1, padx=(0, 5), pady=(0, 6)
                )
                self.metric_tiles[1].grid_configure(
                    row=0, column=1, columnspan=1, padx=(5, 0), pady=(0, 6)
                )
                self.metric_tiles[2].grid_configure(
                    row=1, column=0, columnspan=2, padx=0, pady=0
                )
            else:
                for col in range(3):
                    self.metrics.grid_columnconfigure(col, weight=1, uniform="activity_metric")
                for idx, tile in enumerate(self.metric_tiles):
                    tile.grid_configure(
                        row=0, column=idx, columnspan=1,
                        padx=(0 if idx == 0 else 6, 0 if idx == 2 else 6), pady=0
                    )

        self.metrics.bind("<Configure>", layout_metrics, add="+")

        outer, inner = create_card(content, padding=0)
        outer.pack(fill="both", expand=True, pady=(0, 8))
        toolbar = tk.Frame(inner, bg=COLOR_SURFACE)
        toolbar.pack(fill="x", padx=16, pady=(14, 11))
        self.toolbar_title = make_label(toolbar, "EVENT REGISTER", size=7, color="#64784A",
                                        bg=COLOR_SURFACE, weight="bold")
        self.toolbar_title.pack(side="left")
        controls = tk.Frame(toolbar, bg=COLOR_SURFACE)
        self.toolbar_controls = controls
        controls.pack(side="right")
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(controls, textvariable=self.search_var, width=22)
        self.search_entry.pack(side="left", padx=(0, 7))
        self.search_entry.insert(0, "Search events")
        self.search_entry.bind("<FocusIn>", self._clear_search_hint, add="+")
        self.search_entry.bind("<KeyRelease>", lambda _e: self._apply_filters(), add="+")
        self.search_entry.bind("<Return>", lambda _e: self._apply_filters())
        self.filter_var = tk.StringVar(value="All events")
        self.filter_combo = ttk.Combobox(
            controls, textvariable=self.filter_var, state="readonly", width=18,
            values=("All events", "Successful access", "Failed access", "Account lockouts", "Password changes"),
        )
        self.filter_combo.pack(side="left")
        self.filter_combo.bind("<<ComboboxSelected>>", lambda _e: self._apply_filters())
        make_button(controls, "RESET", self._reset_filters, variant="ghost",
                    padx=7, pady=6, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(5, 0))

        def layout_toolbar(event):
            if event.width < 660:
                self.toolbar_title.pack_forget()
                self.toolbar_title.pack(side="top", anchor="w")
                controls.pack_forget()
                controls.pack(side="top", anchor="w", pady=(9, 0))
                self.search_entry.configure(width=15)
                self.filter_combo.configure(width=14)
            else:
                self.toolbar_title.pack_forget()
                self.toolbar_title.pack(side="left")
                controls.pack_forget()
                controls.pack(side="right")
                self.search_entry.configure(width=22)
                self.filter_combo.configure(width=18)

        toolbar.bind("<Configure>", layout_toolbar, add="+")
        create_hairline(inner, color="#E4E4D9").pack(fill="x")
        self.table_area = tk.Frame(inner, bg=COLOR_SURFACE)
        self.table_area.pack(fill="both", expand=True, padx=12, pady=12)
        cols = ("event", "timestamp", "description")
        self.tree = ttk.Treeview(self.table_area, columns=cols, show="headings",
                                 selectmode="browse", height=12)
        self.tree.heading("event", text="EVENT", anchor="w")
        self.tree.heading("timestamp", text="DATE / TIME", anchor="w")
        self.tree.heading("description", text="WHAT HAPPENED", anchor="w")
        self.tree.column("event", width=170, minwidth=118, stretch=False, anchor="w")
        self.tree.column("timestamp", width=190, minwidth=150, stretch=False, anchor="w")
        self.tree.column("description", width=420, minwidth=180, stretch=True, anchor="w")
        self.tree.tag_configure("even", background=COLOR_SURFACE, foreground=COLOR_INK)
        self.tree.tag_configure("odd", background=COLOR_ROW_ALT, foreground=COLOR_INK)
        self.tree.tag_configure("success", foreground=COLOR_SEMANTIC_GREEN)
        self.tree.tag_configure("danger", foreground=COLOR_SEMANTIC_RED)
        yscroll = ttk.Scrollbar(self.table_area, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        yscroll.pack(side="right", fill="y")
        self.tree.bind("<Configure>", self._resize_columns, add="+")

        self.empty = tk.Frame(inner, bg=COLOR_SURFACE)
        make_label(self.empty, "NO EVENTS TO SHOW", size=8, color="#64784A",
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="center", pady=(30, 8))
        make_label(self.empty, "Your audit trail is clear.", size=15, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="center")
        make_label(self.empty, "Try another filter, or return after an account event has been recorded.",
                   size=8, color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE).pack(anchor="center", pady=(6, 30))

        make_label(content, "Timestamps are stored in UTC and displayed in the system's local timezone.",
                   size=8, color=COLOR_SLATE_MUTED, bg=COLOR_CANVAS).pack(anchor="w", pady=(1, 0))

    def _load_records(self):
        if self.user_id:
            try:
                self.records = get_user_activity(self.user_id,
                                                 db_path=getattr(self.app, "db_path", None)) or []
            except Exception:
                self.records = []
        self._update_metrics()
        self._apply_filters()

    def _update_metrics(self):
        events = [str(rec.get("event_type", "")) for rec in self.records if isinstance(rec, dict)]
        successful = sum(1 for evt in events if "SUCCESS" in evt)
        security = sum(1 for evt in events if "FAILED" in evt or "LOCKED" in evt)
        values = (str(len(self.records)), str(successful), str(security))
        details = ("Recorded for this account", "Completed sign-ins", "Failed attempts and lockouts")
        for tile, value in zip(self.metric_tiles, values):
            tile.value_label.configure(text=value)

    def _clear_search_hint(self, _event=None):
        if self.search_var.get() == "Search events":
            self.search_var.set("")

    def _reset_filters(self):
        self.search_var.set("")
        self.filter_var.set("All events")
        self._apply_filters()

    def _apply_filters(self):
        term = self.search_var.get().strip().lower()
        if term == "search events":
            term = ""
        selected = self.filter_var.get()
        type_map = {
            "Successful access": "LOGIN_SUCCESS",
            "Failed access": "LOGIN_FAILED",
            "Account lockouts": "ACCOUNT_LOCKED",
            "Password changes": "PASSWORD_CHANGED",
        }
        filtered = []
        for record in self.records:
            if not isinstance(record, dict):
                continue
            event = str(record.get("event_type") or record.get("event") or "—")
            description = str(record.get("description") or get_event_description(event))
            timestamp = str(record.get("occurred_at_local") or record.get("timestamp") or record.get("occurred_at") or "—")
            if selected in type_map and event != type_map[selected]:
                continue
            if term and term not in " ".join((event, description, timestamp)).lower():
                continue
            filtered.append({"event": event, "description": description, "timestamp": timestamp})
        self.filtered_records = filtered
        self._render_records()

    def _render_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        if not self.filtered_records:
            self.table_area.pack_forget()
            self.empty.pack(fill="both", expand=True)
            return
        self.empty.pack_forget()
        if not self.table_area.winfo_ismapped():
            self.table_area.pack(fill="both", expand=True, padx=12, pady=12)
        for idx, rec in enumerate(self.filtered_records):
            event = rec["event"]
            timestamp = rec["timestamp"]
            if "T" in timestamp or timestamp.endswith("Z"):
                timestamp = format_local_timestamp(timestamp)
            tags = ["even" if idx % 2 == 0 else "odd"]
            if "SUCCESS" in event:
                tags.append("success")
            elif "FAILED" in event or "LOCKED" in event:
                tags.append("danger")
            self.tree.insert("", "end", values=(event.replace("_", " "), timestamp,
                                                  rec["description"]), tags=tuple(tags))

    def _resize_columns(self, event):
        if event.width > 300:
            event_col = max(120, int(event.width * 0.26))
            time_col = max(150, int(event.width * 0.29))
            self.tree.column("event", width=event_col)
            self.tree.column("timestamp", width=time_col)
            self.tree.column("description", width=max(180, event.width - event_col - time_col - 28))
