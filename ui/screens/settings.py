"""Keystone account preferences and secure credential rotation."""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from activity_service import format_local_timestamp
from ui.components import (
    MessageBanner, PasswordEntryHelper, build_workspace_shell, create_card,
    create_hairline, create_key_value_row, create_page_header,
    create_status_pill, make_button, make_label,
)
from ui.theme import (
    COLOR_CANVAS, COLOR_HAIRLINE, COLOR_INK, COLOR_SEMANTIC_GREEN,
    COLOR_SLATE_LIGHT, COLOR_SLATE_MUTED, COLOR_SURFACE,
)
from validators import calculate_password_strength, validate_password

if TYPE_CHECKING:
    from ui.app import App


class SettingsScreen(ttk.Frame):
    """Review local account details and update the account password."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._trace_ids = []
        self.username = self.app.session.get("username") or "Account"
        raw_created = self.app.session.get("created_at")
        self.created_at = format_local_timestamp(raw_created) if raw_created else "—"
        is_active = self.app.session.get("is_active")
        self.account_status = "Active" if is_active in (1, True) else "Inactive"
        self._build_ui()
        self.bind("<Destroy>", self._cleanup_traces, add="+")

    def _build_ui(self):
        _, _, _, content = build_workspace_shell(
            self, self.app, active="settings", username=self.username
        )
        create_page_header(
            content, "03 / Preferences", "Keep your account in order.",
            "Review your local profile and rotate your password without leaving the workspace.",
        )

        self.grid_frame = tk.Frame(content, bg=COLOR_CANVAS)
        self.grid_frame.pack(fill="x")
        self.grid_frame.grid_columnconfigure(0, weight=42, uniform="settings")
        self.grid_frame.grid_columnconfigure(1, weight=58, uniform="settings")

        profile_outer, profile = create_card(self.grid_frame, padding=18)
        profile_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 4))
        self.profile_outer = profile_outer
        profile_top = tk.Frame(profile, bg=COLOR_SURFACE)
        profile_top.pack(fill="x", pady=(0, 14))
        initials = "".join(part[:1] for part in self.username.split()[:2]).upper() or "K"
        avatar = tk.Frame(profile_top, bg="#E4EED0", width=48, height=48)
        avatar.pack(side="left")
        avatar.pack_propagate(False)
        make_label(avatar, initials, size=16, color="#41562C", bg="#E4EED0",
                   weight="bold", anchor="center").pack(expand=True)
        profile_identity = tk.Frame(profile_top, bg=COLOR_SURFACE)
        profile_identity.pack(side="left", padx=(11, 0), fill="y")
        make_label(profile_identity, self.username, size=13, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w", pady=(5, 2))
        create_status_pill(profile_identity, self.account_status, "success" if self.account_status == "Active" else "danger").pack(anchor="w")
        create_hairline(profile, color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 9))
        make_label(profile, "PROFILE METADATA", size=7, color="#64784A",
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w", pady=(0, 3))
        create_key_value_row(profile, "Username", self.username)
        create_key_value_row(profile, "Member since", self.created_at)
        create_key_value_row(profile, "Storage", "Local SQLite database")
        create_key_value_row(profile, "Password hashing", "PBKDF2 / HMAC-SHA256", is_last=True)
        make_button(profile, "Sign out from this device  ↗", self._handle_logout,
                    variant="danger", padx=12, pady=9,
                    font=("Segoe UI", 8, "bold")).pack(fill="x", pady=(18, 0))

        password_outer, password = create_card(self.grid_frame, padding=18, accent=True)
        password_outer.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 4))
        self.password_outer = password_outer
        make_label(password, "CREDENTIAL MANAGEMENT", size=7, color="#64784A",
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w")
        make_label(password, "Change password", size=15, color=COLOR_INK,
                   bg=COLOR_SURFACE, weight="bold").pack(anchor="w", pady=(4, 3))
        make_label(password, "Verify your current password, then choose a new one.",
                   size=8, color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE).pack(anchor="w", pady=(0, 11))
        create_hairline(password, color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 11))

        self.current_pass_helper = PasswordEntryHelper(password, "Current password", parent_bg=COLOR_SURFACE)
        self.current_pass_helper.container.pack(fill="x", pady=(0, 9))
        self.new_pass_helper = PasswordEntryHelper(password, "New password", parent_bg=COLOR_SURFACE)
        self.new_pass_helper.container.pack(fill="x", pady=(0, 5))

        meter = tk.Frame(password, bg=COLOR_SURFACE)
        meter.pack(fill="x", pady=(0, 9))
        meter_head = tk.Frame(meter, bg=COLOR_SURFACE)
        meter_head.pack(fill="x")
        make_label(meter_head, "PASSWORD STRENGTH", size=7, color=COLOR_SLATE_MUTED,
                   bg=COLOR_SURFACE, weight="bold").pack(side="left")
        self.strength_status = make_label(meter_head, "Awaiting input", size=7,
                                          color=COLOR_SLATE_LIGHT, bg=COLOR_SURFACE,
                                          weight="bold")
        self.strength_status.pack(side="right")
        self.strength_bar = tk.Canvas(meter, height=5, bg="#E4E5DB",
                                      highlightthickness=0, bd=0)
        self.strength_bar.pack(fill="x", pady=(5, 0))
        self.strength_bar.bind("<Configure>", self._redraw_strength_bar, add="+")

        self.confirm_new_helper = PasswordEntryHelper(password, "Confirm new password", parent_bg=COLOR_SURFACE)
        self.confirm_new_helper.container.pack(fill="x", pady=(0, 5))
        self.match_feedback = make_label(self.confirm_new_helper.container, "", size=7,
                                         color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE,
                                         weight="bold")
        self.match_feedback.pack(anchor="e", pady=(3, 0))

        self.banner = MessageBanner(password, bg=COLOR_SURFACE, reserve_space=True)
        self.banner.frame.pack_configure(pady=(0, 4))
        self.update_btn = make_button(password, "Update password   →",
                                      self._handle_update_password,
                                      variant="primary", padx=16, pady=11)
        self.update_btn.pack(fill="x")

        self._current_score = 0
        self._current_color = COLOR_HAIRLINE
        t1 = self.new_pass_helper.entry_var.trace_add("write", self._on_new_password_changed)
        t2 = self.confirm_new_helper.entry_var.trace_add("write", self._on_confirm_changed)
        self._trace_ids.extend([
            (self.new_pass_helper.entry_var, t1),
            (self.confirm_new_helper.entry_var, t2),
        ])
        self.current_pass_helper.entry.bind("<Return>", lambda _e: self.new_pass_helper.entry.focus_set())
        self.new_pass_helper.entry.bind("<Return>", lambda _e: self.confirm_new_helper.entry.focus_set())
        self.confirm_new_helper.entry.bind("<Return>", lambda _e: self._handle_update_password())

        self.grid_frame.bind("<Configure>", self._layout_cards, add="+")

    def _layout_cards(self, event):
        # Let content determine the layout: stack cards before fields become cramped.
        if event.width < 720:
            self.profile_outer.grid_configure(row=0, column=0, columnspan=2, padx=0)
            self.password_outer.grid_configure(row=1, column=0, columnspan=2, padx=0)
        else:
            self.profile_outer.grid_configure(row=0, column=0, columnspan=1, padx=(0, 8))
            self.password_outer.grid_configure(row=0, column=1, columnspan=1, padx=(8, 0))

    def _cleanup_traces(self, event=None):
        if event is not None and event.widget is not self:
            return
        for var, tid in self._trace_ids:
            try:
                var.trace_remove("write", tid)
            except Exception:
                pass
        self._trace_ids.clear()

    def _on_new_password_changed(self, *_args):
        if not self.winfo_exists():
            return
        password = self.new_pass_helper.get()
        if not password:
            self._current_score, self._current_color = 0, COLOR_HAIRLINE
            self.strength_status.configure(text="Awaiting input", fg=COLOR_SLATE_LIGHT)
            self.strength_bar.delete("all")
        else:
            score, label, color = calculate_password_strength(password)
            self._current_score, self._current_color = score, color
            self.strength_status.configure(text=f"{label}  /  {score}%", fg=color)
            self._redraw_strength_bar()
        self._update_matching_status()

    def _on_confirm_changed(self, *_args):
        if self.winfo_exists():
            self._update_matching_status()

    def _update_matching_status(self):
        new_pwd, confirm = self.new_pass_helper.get(), self.confirm_new_helper.get()
        if not new_pwd or not confirm:
            self.match_feedback.configure(text="", fg=COLOR_SLATE_MUTED)
        elif new_pwd == confirm:
            self.match_feedback.configure(text="✓  Passwords match", fg=COLOR_SEMANTIC_GREEN)
        else:
            self.match_feedback.configure(text="!  Passwords do not match", fg="#B14B43")

    def _redraw_strength_bar(self, _event=None):
        if not self.winfo_exists():
            return
        self.strength_bar.delete("all")
        width = max(1, self.strength_bar.winfo_width())
        fill_width = int(width * (getattr(self, "_current_score", 0) / 100))
        if fill_width:
            self.strength_bar.create_rectangle(0, 0, fill_width, 5,
                                               fill=getattr(self, "_current_color", COLOR_HAIRLINE),
                                               outline="")

    def _handle_update_password(self):
        user_id = self.app.session.get("user_id")
        if not user_id:
            self.banner.show_error("No active user session was found.")
            return
        current_pwd = self.current_pass_helper.get()
        new_pwd = self.new_pass_helper.get()
        confirm_pwd = self.confirm_new_helper.get()
        if not current_pwd:
            self.banner.show_error("Enter your current password to continue.")
            self.current_pass_helper.entry.focus_set()
            return
        if not new_pwd:
            self.banner.show_error("Choose a new password before saving.")
            self.new_pass_helper.entry.focus_set()
            return
        if new_pwd != confirm_pwd:
            self.banner.show_error("The new password and confirmation do not match.")
            self.confirm_new_helper.entry.focus_set()
            return
        is_valid, missing_rules = validate_password(new_pwd)
        if not is_valid:
            detail = missing_rules[0] if isinstance(missing_rules, list) and missing_rules else str(missing_rules)
            self.banner.show_error(f"Password requirements not met: {detail}")
            self.new_pass_helper.entry.focus_set()
            return

        self.update_btn.configure(state="disabled", text="Updating password…")
        self.update_idletasks()
        try:
            from auth_service import change_password
            success, message = change_password(
                user_id, current_pwd, new_pwd, confirm_pwd,
                db_path=getattr(self.app, "db_path", None),
            )
            if success:
                self.banner.show_success(message)
                self.current_pass_helper.clear()
                self.new_pass_helper.clear()
                self.confirm_new_helper.clear()
            else:
                self.banner.show_error(message)
                if "current password" in message.lower():
                    self.current_pass_helper.entry.focus_set()
                else:
                    self.new_pass_helper.entry.focus_set()
        finally:
            if self.winfo_exists():
                self.update_btn.configure(state="normal", text="Update password   →")

    def _handle_logout(self):
        self.app.clear_session()
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
