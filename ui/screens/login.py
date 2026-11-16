"""
Login Screen for Desktop Application.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Application branding and title header.
- Username and password inputs with show/hide password toggle.
- Validation message banner.
- Login action button with placeholder notification.
- Navigation to Signup and direct preview to Dashboard.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING
from ui.components import MessageBanner, PasswordEntryHelper, create_card, create_labeled_entry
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


class LoginScreen(ttk.Frame):
    """Screen 1: User Login interface."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        # Configure root grid weights for responsive centering
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self) -> None:
        """Constructs the centered card layout and form fields."""
        # Main center wrapper frame
        center_wrapper = ttk.Frame(self, style="TFrame")
        center_wrapper.grid(row=0, column=0, padx=20, pady=20)

        # 1. Branding Header
        brand_frame = ttk.Frame(center_wrapper, style="TFrame")
        brand_frame.pack(fill="x", pady=(0, 16))

        badge = ttk.Label(
            brand_frame,
            text="CSM 216 • SECURE AUTH",
            style="BrandBadge.TLabel",
        )
        badge.pack(anchor="center", pady=(0, 8))

        title = ttk.Label(
            brand_frame,
            text="Welcome Back",
            style="Title.TLabel",
        )
        title.pack(anchor="center")

        subtitle = ttk.Label(
            brand_frame,
            text="Enter your credentials to access your secure account",
            style="Subtitle.TLabel",
        )
        subtitle.pack(anchor="center", pady=(4, 0))

        # 2. Card Container
        card_outer, card_inner = create_card(center_wrapper, padding=28)
        card_outer.pack(fill="x", ipadx=40)

        # Message Banner area
        self.banner = MessageBanner(card_inner)

        # Username Field
        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            card_inner,
            label_text="Username",
            placeholder="Enter your username",
        )

        # Password Field with Show/Hide toggle
        self.password_helper = PasswordEntryHelper(
            card_inner,
            label_text="Password",
            placeholder="Enter your password",
        )

        # Primary Login Button
        self.login_btn = ttk.Button(
            card_inner,
            text="Log In",
            style="Primary.TButton",
            command=self._handle_login_click,
            cursor="hand2",
        )
        self.login_btn.pack(fill="x", pady=(8, 14))

        # Navigation to Signup
        signup_row = ttk.Frame(card_inner, style="Card.TFrame")
        signup_row.pack(anchor="center", pady=(4, 0))

        signup_label = ttk.Label(
            signup_row,
            text="Don't have an account?",
            style="Card.TLabel",
        )
        signup_label.pack(side="left", padx=(0, 4))

        signup_link = ttk.Button(
            signup_row,
            text="Sign Up",
            style="Ghost.TButton",
            command=self._goto_signup,
            cursor="hand2",
        )
        signup_link.pack(side="left")

        # Demo navigation shortcut (allows evaluator to preview all screens directly)
        demo_row = ttk.Frame(center_wrapper, style="TFrame")
        demo_row.pack(anchor="center", pady=(16, 0))

        demo_btn = ttk.Button(
            demo_row,
            text="Preview Dashboard (UI Demo) →",
            style="Ghost.TButton",
            command=self._goto_dashboard_demo,
            cursor="hand2",
        )
        demo_btn.pack()

    def _handle_login_click(self) -> None:
        """Placeholder action for Login button in Phase 2."""
        username = self.user_var.get().strip()
        if not username:
            self.banner.show_info(
                "UI Foundation Active: Enter credentials in Phase 4."
            )
        else:
            self.banner.show_info(
                f"Ready for Phase 4: Authentication logic will verify '{username}'."
            )

    def _goto_signup(self) -> None:
        """Navigates to Signup screen."""
        from ui.screens.signup import SignupScreen
        self.app.show_screen(SignupScreen)

    def _goto_dashboard_demo(self) -> None:
        """Direct navigation for testing and evaluating dashboard during Phase 2."""
        from ui.screens.dashboard import DashboardScreen
        self.app.show_screen(DashboardScreen, demo_mode=True)
