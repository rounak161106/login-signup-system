"""Keystone account creation with live policy and password feedback."""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Dict

from auth_service import register_user
from ui.components import (
    MessageBanner, PasswordEntryHelper, build_auth_shell,
    create_hairline, create_labeled_entry, make_button, make_label,
)
from ui.theme import (
    COLOR_ACCENT, COLOR_CANVAS, COLOR_DARK, COLOR_HAIRLINE,
    COLOR_INK, COLOR_SEMANTIC_GREEN, COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED, COLOR_SURFACE,
)
from validators import calculate_password_strength, get_password_policy_status

if TYPE_CHECKING:
    from ui.app import App


class SignupScreen(ttk.Frame):
    """Create a new local account, with clear and live password guidance."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._trace_ids = []
        self._build_ui()
        self.bind("<Destroy>", self._cleanup_traces, add="+")

    def _build_ui(self):
        _, left, _, self.form_frame = build_auth_shell(
            self,
            title="Make security\nyour starting point.",
            eyebrow="CREATE A PRIVATE ACCOUNT",
            description="A few deliberate checks help create a stronger passphrase without making the process feel like a chore.",
            right_heading="New identity  /  02",
            right_subtitle="Create your account.",
        )

        # Reallocate the visual rail for the live policy checklist on this form.
        # The five rules are sourced from validators.py and update while typing.
        left._status_footer.pack_forget()
        left._security_art.configure(height=94)
        left._security_art.pack_configure(pady=(10, 0))
        self.policy_panel = tk.Frame(left, bg=COLOR_DARK)
        self.policy_panel.pack(side="bottom", fill="x", padx=28, pady=(0, 22))
        create_hairline(self.policy_panel, color="#39443A").pack(fill="x", pady=(0, 4))
        make_label(self.policy_panel, "THE FIVE-PART PASSWORD CHECK", size=8,
                   color=COLOR_ACCENT, bg=COLOR_DARK, weight="bold").pack(anchor="w", pady=(0, 8))
        rules_def = [
            ("length", "8 characters or more"),
            ("uppercase", "An uppercase letter"),
            ("lowercase", "A lowercase letter"),
            ("digit", "At least one number"),
            ("special", "A special symbol"),
        ]
        self.checklist_rows: Dict[str, Dict[str, tk.Label]] = {}
        for key, text in rules_def:
            row = tk.Frame(self.policy_panel, bg=COLOR_DARK)
            row.pack(fill="x", pady=2)
            icon = make_label(row, "○", size=10, color="#778477", bg=COLOR_DARK, weight="bold")
            icon.pack(side="left", padx=(0, 9))
            label = make_label(row, text, size=8, color="#AAB4A5", bg=COLOR_DARK)
            label.pack(side="left")
            self.checklist_rows[key] = {"icon": icon, "label": label}

        make_label(self.form_frame,
                   "Choose a username and build a passphrase that satisfies each rule.",
                   size=9, color=COLOR_SLATE_MUTED, bg=COLOR_CANVAS,
                   wraplength=430).pack(anchor="w", pady=(0, 13))
        create_hairline(self.form_frame, color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 13))

        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            self.form_frame, "Username", "3–20 characters", bg=COLOR_CANVAS
        )
        self.user_frame.pack(fill="x", pady=(0, 9))
        self.password_helper = PasswordEntryHelper(
            self.form_frame, "Password", parent_bg=COLOR_CANVAS
        )
        self.password_helper.container.pack(fill="x", pady=(0, 5))

        meter = tk.Frame(self.form_frame, bg=COLOR_CANVAS)
        meter.pack(fill="x", pady=(0, 9))
        meter_top = tk.Frame(meter, bg=COLOR_CANVAS)
        meter_top.pack(fill="x")
        make_label(meter_top, "PASSWORD STRENGTH", size=7, color=COLOR_SLATE_MUTED,
                   bg=COLOR_CANVAS, weight="bold").pack(side="left")
        self.strength_status = make_label(meter_top, "Awaiting input", size=7,
                                          color=COLOR_SLATE_LIGHT, bg=COLOR_CANVAS,
                                          weight="bold")
        self.strength_status.pack(side="right")
        self.strength_bar = tk.Canvas(meter, height=5, bg=COLOR_HAIRLINE,
                                      highlightthickness=0, bd=0)
        self.strength_bar.pack(fill="x", pady=(6, 0))
        self.strength_bar.bind("<Configure>", self._redraw_strength_bar, add="+")

        self.confirm_helper = PasswordEntryHelper(
            self.form_frame, "Confirm password", parent_bg=COLOR_CANVAS
        )
        self.confirm_helper.container.pack(fill="x", pady=(0, 4))
        self.match_feedback = make_label(self.confirm_helper.container, "", size=7,
                                         color=COLOR_SLATE_MUTED, bg=COLOR_CANVAS,
                                         weight="bold")
        self.match_feedback.pack(anchor="e", pady=(4, 0))

        self.banner = MessageBanner(self.form_frame, bg=COLOR_CANVAS, reserve_space=True)
        self.banner.frame.pack_configure(pady=(0, 4))
        self.signup_btn = make_button(self.form_frame, "Create local account   →",
                                      self._handle_signup_click, variant="primary",
                                      padx=18, pady=12)
        self.signup_btn.pack(fill="x", pady=(0, 12))

        footer = tk.Frame(self.form_frame, bg=COLOR_CANVAS)
        footer.pack(fill="x")
        make_label(footer, "Already registered?", size=9, color=COLOR_SLATE_MUTED,
                   bg=COLOR_CANVAS).pack(side="left")
        make_button(footer, "Return to sign in  ↗", self._goto_login,
                    variant="ghost", padx=7, pady=4,
                    font=("Segoe UI", 9, "bold")).pack(side="left", padx=(5, 0))

        self._current_score = 0
        self._current_color = COLOR_HAIRLINE
        t1 = self.password_helper.entry_var.trace_add("write", self._on_password_changed)
        t2 = self.confirm_helper.entry_var.trace_add("write", self._on_confirm_changed)
        self._trace_ids.extend([
            (self.password_helper.entry_var, t1),
            (self.confirm_helper.entry_var, t2),
        ])
        self.user_entry.bind("<Return>", lambda _e: self.password_helper.entry.focus_set())
        self.password_helper.entry.bind("<Return>", lambda _e: self.confirm_helper.entry.focus_set())
        self.confirm_helper.entry.bind("<Return>", lambda _e: self._handle_signup_click())

    def _cleanup_traces(self, event=None):
        if event is not None and event.widget is not self:
            return
        for var, trace_id in self._trace_ids:
            try:
                var.trace_remove("write", trace_id)
            except Exception:
                pass
        self._trace_ids.clear()

    def _on_password_changed(self, *_args):
        if not self.winfo_exists():
            return
        password = self.password_helper.get()
        status = get_password_policy_status(password)
        for key, row in self.checklist_rows.items():
            passed = bool(status.get(key))
            row["icon"].configure(text="✓" if passed else "○",
                                  fg=COLOR_ACCENT if passed else "#778477")
            row["label"].configure(fg="#F0F3E7" if passed else "#AAB4A5",
                                   font=("Segoe UI", 8, "bold" if passed else "normal"))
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
        password, confirm = self.password_helper.get(), self.confirm_helper.get()
        if not password or not confirm:
            self.match_feedback.configure(text="", fg=COLOR_SLATE_MUTED)
        elif password == confirm:
            self.match_feedback.configure(text="✓  Passwords match", fg=COLOR_SEMANTIC_GREEN)
        else:
            self.match_feedback.configure(text="!  Passwords do not match", fg="#B14B43")

    def _redraw_strength_bar(self, _event=None):
        if not self.winfo_exists():
            return
        self.strength_bar.delete("all")
        width = max(1, self.strength_bar.winfo_width())
        fill_width = int(width * (getattr(self, "_current_score", 0) / 100))
        if fill_width > 0:
            self.strength_bar.create_rectangle(0, 0, fill_width, 5,
                                               fill=getattr(self, "_current_color", COLOR_ACCENT),
                                               outline="")

    def _handle_signup_click(self):
        self.banner.clear()
        username = self.user_var.get()
        password = self.password_helper.get()
        confirm_password = self.confirm_helper.get()
        if not username.strip():
            self.banner.show_error("Choose a username before creating the account.")
            self.user_entry.focus_set()
            return
        self.signup_btn.configure(state="disabled", text="Creating your account…")
        self.update_idletasks()
        try:
            success, message = register_user(
                username, password, confirm_password,
                db_path=getattr(self.app, "db_path", None),
            )
            if not success:
                self.banner.show_error(message)
                msg = message.lower()
                if "username" in msg:
                    self.user_entry.focus_set()
                elif "match" in msg:
                    self.confirm_helper.entry.focus_set()
                else:
                    self.password_helper.entry.focus_set()
            else:
                self.user_var.set("")
                self.password_helper.clear()
                self.confirm_helper.clear()
                from ui.screens.login import LoginScreen
                self.app.show_screen(LoginScreen,
                                     success_message="Account created. Sign in with your new credentials.")
        finally:
            if self.winfo_exists():
                self.signup_btn.configure(state="normal", text="Create local account   →")

    def _goto_login(self):
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
