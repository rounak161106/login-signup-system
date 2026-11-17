"""Keystone sign-in screen — secure, focused, and visually distinctive."""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional

from ui.components import (
    MessageBanner, PasswordEntryHelper, build_auth_shell,
    create_hairline, create_labeled_entry, make_button, make_label,
)
from ui.theme import (
    COLOR_CANVAS, COLOR_DARK, COLOR_FOCUS_RING, COLOR_HAIRLINE,
    COLOR_INK, COLOR_SLATE_MUTED, COLOR_SURFACE,
)

if TYPE_CHECKING:
    from ui.app import App


class LoginScreen(ttk.Frame):
    """Authenticate a local account and establish the in-memory session."""

    def __init__(self, parent: tk.Widget, app: "App", success_message: Optional[str] = None, **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.initial_success_message = success_message
        self._build_ui()
        if self.initial_success_message:
            self.banner.show_success(self.initial_success_message)

    def _build_ui(self):
        _, _, right, self.form_frame = build_auth_shell(
            self,
            title="Identity,\nkept yours.",
            eyebrow="A PRIVATE SPACE FOR YOUR ACCOUNT",
            description="A local-first sign-in experience. Your profile stays on this device, protected by deliberately strong password handling.",
            right_heading="Secure access  /  01",
            right_subtitle="Welcome back.",
        )

        make_label(self.form_frame,
                   "Sign in to review your account, security posture, and recent activity.",
                   size=9, color=COLOR_SLATE_MUTED, bg=COLOR_CANVAS,
                   wraplength=420).pack(anchor="w", pady=(0, 18))
        create_hairline(self.form_frame, color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 18))

        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            self.form_frame, "Username", "Your username", bg=COLOR_CANVAS
        )
        self.user_frame.pack(fill="x", pady=(0, 13))
        self.password_helper = PasswordEntryHelper(
            self.form_frame, "Password", "Your password", parent_bg=COLOR_CANVAS
        )
        self.password_helper.container.pack(fill="x", pady=(0, 4))

        self.banner = MessageBanner(self.form_frame, bg=COLOR_CANVAS, reserve_space=True)
        self.banner.frame.pack_configure(pady=(0, 4))

        self.login_btn = make_button(
            self.form_frame, "Continue to your account   →",
            self._handle_login_click, variant="primary", padx=18, pady=13,
        )
        self.login_btn.pack(fill="x", pady=(0, 15))

        footer = tk.Frame(self.form_frame, bg=COLOR_CANVAS)
        footer.pack(fill="x")
        make_label(footer, "New to Keystone?", size=9,
                   color=COLOR_SLATE_MUTED, bg=COLOR_CANVAS).pack(side="left")
        self.signup_link = make_button(
            footer, "Create an account  ↗", self._goto_signup,
            variant="ghost", padx=7, pady=4,
            font=("Segoe UI", 9, "bold"),
        )
        self.signup_link.pack(side="left", padx=(5, 0))

        footnote = make_label(self.form_frame, "PBKDF2 • LOCAL SQLITE • SESSION-ISOLATED",
                              size=7, color=COLOR_SLATE_MUTED, bg=COLOR_CANVAS,
                              weight="bold", family="Consolas")
        footnote.pack(anchor="w", pady=(28, 0))

        self.user_entry.bind("<Return>", lambda _e: self.password_helper.entry.focus_set())
        self.password_helper.entry.bind("<Return>", lambda _e: self._handle_login_click())
        self.bind("<Destroy>", self._on_destroy, add="+")

    def _on_destroy(self, event):
        # Avoid leaving credentials in an entry widget after navigation.
        if event.widget is self:
            try:
                self.password_helper.clear()
            except Exception:
                pass

    def _handle_login_click(self):
        if str(self.login_btn.cget("state")) == "disabled":
            return
        username = self.user_var.get().strip()
        password = self.password_helper.get()
        self.banner.clear()
        if not username or not password:
            self.banner.show_error("Enter both your username and password to continue.")
            (self.user_entry if not username else self.password_helper.entry).focus_set()
            return

        self.login_btn.configure(state="disabled", text="Verifying credentials…")
        self.update_idletasks()
        try:
            from auth_service import authenticate_user
            success, message, user_data, failure_reason = authenticate_user(
                username, password, db_path=getattr(self.app, "db_path", None)
            )
            if success and user_data:
                self.app.session = {
                    "user_id": user_data["user_id"],
                    "username": user_data["username"],
                    "created_at": user_data["created_at"],
                    "previous_login_at": user_data["previous_login_at"],
                    "is_active": user_data["is_active"],
                    "session_started_at": user_data.get("session_started_at"),
                }
                self.password_helper.clear()
                self.user_var.set("")
                from ui.screens.dashboard import DashboardScreen
                self.app.show_screen(DashboardScreen)
            else:
                self.password_helper.clear()
                self.banner.show_error(message)
                self.password_helper.entry.focus_set()
        finally:
            if self.winfo_exists():
                self.login_btn.configure(state="normal", text="Continue to your account   →")

    def _goto_signup(self):
        from ui.screens.signup import SignupScreen
        self.app.show_screen(SignupScreen)
