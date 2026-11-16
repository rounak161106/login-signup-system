"""
Login Screen for Desktop Application.
Editorial / Swiss-Inspired Desktop Utility Prototype.

Provides:
- Asymmetric 40/60 split-pane composition.
- Left Pane: Product branding, clear purpose, security posture points.
- Right Pane: Centered, clean form workspace with hairline inputs,
  Show/Hide password toggle, fixed-height inline feedback zone,
  authoritative Deep Indigo primary action, and Signup navigation link.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional
from ui.components import MessageBanner, PasswordEntryHelper, create_hairline, create_labeled_entry
from ui.theme import (
    COLOR_CHARCOAL,
    COLOR_HAIRLINE,
    COLOR_INDIGO,
    COLOR_INDIGO_HOVER,
    COLOR_INK,
    COLOR_PANEL_LEFT,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SURFACE,
    FONT_DISPLAY_1,
    FONT_FIELD_LABEL,
    FONT_SMALL,
)

if TYPE_CHECKING:
    from ui.app import App


class LoginScreen(ttk.Frame):
    """Screen 1: User Login interface (Editorial Split-Pane Architecture)."""

    def __init__(
        self,
        parent: tk.Widget,
        app: "App",
        success_message: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(parent, style="TFrame")
        self.app = app
        self.initial_success_message = success_message

        # Asymmetric column layout: 40% left pane, 1px divider, 60% right pane
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=4)  # Left Pane (40%)
        self.grid_columnconfigure(1, weight=0)  # Hairline Divider
        self.grid_columnconfigure(2, weight=6)  # Right Pane (60%)

        self._build_ui()

        # Display initial success notification if redirected from registration
        if self.initial_success_message:
            self.banner.show_success(self.initial_success_message)

    def _build_ui(self) -> None:
        """Constructs the asymmetric split-pane layout and editorial widgets."""
        # =============================================================
        # 1. LEFT PANE: Identity & Guidance (40%)
        # =============================================================
        left_pane = tk.Frame(self, bg=COLOR_PANEL_LEFT)
        left_pane.grid(row=0, column=0, sticky="nsew")

        # Top Content Frame inside Left Pane
        left_content = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        left_content.pack(fill="x", padx=36, pady=36)

        # Eyebrow / Application Identity (Academic identifiers removed)
        eyebrow = tk.Label(
            left_content,
            text="LOGIN AND SIGNUP SYSTEM",
            font=("Segoe UI", 9, "bold"),
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        eyebrow.pack(fill="x", pady=(0, 4))

        # Context Header
        context_title = tk.Label(
            left_content,
            text="ACCOUNT ACCESS",
            font=("Segoe UI", 13, "bold"),
            fg=COLOR_INK,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        context_title.pack(fill="x", pady=(0, 14))

        # Hairline divider
        divider_left = create_hairline(left_content, orient="horizontal", color=COLOR_HAIRLINE)
        divider_left.pack(fill="x", pady=(0, 20))

        # Purpose narrative
        purpose = tk.Label(
            left_content,
            text="Welcome to your secure desktop\naccount portal.",
            font=("Segoe UI", 10),
            fg=COLOR_CHARCOAL,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            anchor="w",
        )
        purpose.pack(fill="x", pady=(0, 20))

        # Security Posture Feature Points
        features = [
            "Offline & Private",
            "Local Storage Protection",
            "Automatic Lockout Defense",
        ]
        for feat in features:
            feat_row = tk.Frame(left_content, bg=COLOR_PANEL_LEFT)
            feat_row.pack(fill="x", pady=(0, 8))
            bullet = tk.Label(
                feat_row,
                text="•",
                font=("Segoe UI", 11, "bold"),
                fg=COLOR_INDIGO,
                bg=COLOR_PANEL_LEFT,
            )
            bullet.pack(side="left", padx=(0, 8))
            feat_text = tk.Label(
                feat_row,
                text=feat,
                font=("Segoe UI", 10),
                fg=COLOR_CHARCOAL,
                bg=COLOR_PANEL_LEFT,
            )
            feat_text.pack(side="left")

        # Explanatory Note
        narrative = tk.Label(
            left_content,
            text="Enter your registered credentials to authenticate and view your account overview.",
            font=("Segoe UI", 9),
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            wraplength=260,
            anchor="w",
        )
        narrative.pack(fill="x", pady=(20, 0))

        # Left Pane Footer: Session badge
        footer_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        footer_frame.pack(side="bottom", fill="x", padx=36, pady=28)

        session_badge = tk.Label(
            footer_frame,
            text="Secure Desktop Session",
            font=("Segoe UI", 9),
            fg=COLOR_SLATE_LIGHT,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        session_badge.pack(anchor="w")

        # =============================================================
        # 2. STRUCTURAL HAIRLINE DIVIDER (1px)
        # =============================================================
        divider_vert = create_hairline(self, orient="vertical", color=COLOR_HAIRLINE)
        divider_vert.grid(row=0, column=1, sticky="ns")

        # =============================================================
        # 3. RIGHT PANE: Active Form Workspace (60%)
        # =============================================================
        right_pane = tk.Frame(self, bg=COLOR_SURFACE)
        right_pane.grid(row=0, column=2, sticky="nsew")

        # Proportional centering grid inside right pane
        right_pane.grid_rowconfigure(0, weight=1)
        right_pane.grid_rowconfigure(2, weight=1)
        right_pane.grid_columnconfigure(0, weight=1)
        right_pane.grid_columnconfigure(1, weight=3)
        right_pane.grid_columnconfigure(2, weight=1)

        # Form Container Frame
        form_frame = tk.Frame(right_pane, bg=COLOR_SURFACE)
        form_frame.grid(row=1, column=1, sticky="ew", padx=20, pady=24)

        # Form Header
        form_title = tk.Label(
            form_frame,
            text="Sign In",
            font=FONT_DISPLAY_1,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        form_title.pack(fill="x", pady=(0, 4))

        form_subtitle = tk.Label(
            form_frame,
            text="Enter your username and password to continue.",
            font=("Segoe UI", 10),
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        form_subtitle.pack(fill="x", pady=(0, 14))

        divider_right = create_hairline(form_frame, orient="horizontal", color=COLOR_HAIRLINE)
        divider_right.pack(fill="x", pady=(0, 20))

        # Username Field
        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            form_frame,
            label_text="USERNAME",
            placeholder="Enter your username",
            bg=COLOR_SURFACE,
        )

        # Password Field with integrated Show/Hide toggle
        self.password_helper = PasswordEntryHelper(
            form_frame,
            label_text="PASSWORD",
            placeholder="Enter your password",
            parent_bg=COLOR_SURFACE,
        )

        # Fixed 28px Inline Feedback Zone (No Layout Shift)
        self.banner = MessageBanner(
            form_frame,
            bg=COLOR_SURFACE,
            reserve_space=True,
        )

        # Primary Action Button
        self.login_btn = ttk.Button(
            form_frame,
            text="Sign In  →",
            style="Primary.TButton",
            command=self._handle_login_click,
            cursor="hand2",
        )
        self.login_btn.pack(fill="x", pady=(4, 16))

        # Navigation to Signup
        signup_row = tk.Frame(form_frame, bg=COLOR_SURFACE)
        signup_row.pack(anchor="w", pady=(2, 0))

        signup_label = tk.Label(
            signup_row,
            text="New to the system?",
            font=("Segoe UI", 10),
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
        )
        signup_label.pack(side="left", padx=(0, 6))

        self.signup_link = tk.Button(
            signup_row,
            text="Create a new account",
            relief="flat",
            bd=0,
            bg=COLOR_SURFACE,
            fg=COLOR_INDIGO,
            activebackground=COLOR_SURFACE,
            activeforeground=COLOR_INDIGO_HOVER,
            font=("Segoe UI", 10, "bold"),
            command=self._goto_signup,
            cursor="hand2",
        )
        self.signup_link.pack(side="left")

        # Fluid keyboard navigation
        self.user_entry.bind(
            "<Return>",
            lambda _e: self.password_helper.entry.focus_set(),
        )
        self.password_helper.entry.bind(
            "<Return>",
            lambda _e: self._handle_login_click(),
        )

    def _handle_login_click(self) -> None:
        """Placeholder action for Login button prior to Phase 4."""
        username = self.user_var.get().strip()
        if not username:
            self.banner.show_info("Please enter your username to continue.")
        else:
            self.banner.show_info(
                f"Ready for Phase 4: Authentication will verify '{username}'."
            )

    def _goto_signup(self) -> None:
        """Navigates to Signup screen."""
        from ui.screens.signup import SignupScreen
        self.app.show_screen(SignupScreen)
