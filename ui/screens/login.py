"""
Login Screen for Desktop Application.
Editorial / Swiss-Inspired Desktop Utility (Compositional Refinement).

Provides:
- Asymmetric 40/60 split-pane composition.
- Left Pane: Typographic identity masthead, responsive non-clipping headline
  (22pt at compact, 30pt at widescreen), intentional vertical rhythm,
  structured specification rows with hairline rules, and grounded system baseline.
- Right Pane: Pure white workspace with subtle editorial identifier,
  responsive form container clamped to 480-500px, hairline inputs (41px),
  integrated password toggle, fixed-height zero-shift feedback zone (28px),
  and authoritative Deep Indigo primary action (43px).
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional
from ui.components import MessageBanner, PasswordEntryHelper, create_hairline, create_labeled_entry
from ui.theme import (
    COLOR_CHARCOAL,
    COLOR_FOCUS_RING,
    COLOR_HAIRLINE,
    COLOR_INDIGO,
    COLOR_INDIGO_HOVER,
    COLOR_INK,
    COLOR_PANEL_LEFT,
    COLOR_SEMANTIC_GREEN,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SURFACE,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_CAPTION,
    FONT_DISPLAY_1,
    FONT_EYEBROW,
    FONT_HERO,
    FONT_SECTION,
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
        self.grid_columnconfigure(0, weight=4, uniform="pane")  # Left Pane (40%)
        self.grid_columnconfigure(1, weight=0)                  # Hairline Divider
        self.grid_columnconfigure(2, weight=6, uniform="pane")  # Right Pane (60%)

        self._build_ui()

        # Display initial success notification if redirected from registration
        if self.initial_success_message:
            self.banner.show_success(self.initial_success_message)

    def _build_ui(self) -> None:
        """Constructs the refined editorial split-pane layout."""
        # =============================================================
        # 1. LEFT PANE: Typographic Identity & Posture (40%)
        # =============================================================
        left_pane = tk.Frame(self, bg=COLOR_PANEL_LEFT)
        left_pane.grid(row=0, column=0, sticky="nsew")

        # 1A. Bottom System Baseline (Anchored firmly at bottom)
        self.bottom_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        self.bottom_frame.pack(side="bottom", fill="x", padx=24, pady=(0, 16))

        sep_bottom = create_hairline(self.bottom_frame, orient="horizontal", color=COLOR_HAIRLINE)
        sep_bottom.pack(fill="x", pady=(0, 6))

        status_row = tk.Frame(self.bottom_frame, bg=COLOR_PANEL_LEFT)
        status_row.pack(fill="x")

        status_dot = tk.Label(
            status_row,
            text="●",
            font=("Segoe UI", 7),
            fg=COLOR_SEMANTIC_GREEN,
            bg=COLOR_PANEL_LEFT,
        )
        status_dot.pack(side="left", padx=(0, 5))

        status_text = tk.Label(
            status_row,
            text="LOCAL ENVIRONMENT ACTIVE",
            font=FONT_EYEBROW,
            fg=COLOR_CHARCOAL,
            bg=COLOR_PANEL_LEFT,
        )
        status_text.pack(side="left")

        session_sub = tk.Label(
            self.bottom_frame,
            text="Private single-node session",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_LIGHT,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        session_sub.pack(anchor="w", pady=(1, 0))

        # 1B. Upper Section: Product Identity, Headline & Narrative
        self.top_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        self.top_frame.pack(fill="x", padx=24, pady=(16, 0))

        product_id = tk.Label(
            self.top_frame,
            text="LOGIN AND SIGNUP SYSTEM",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        product_id.pack(anchor="w", pady=(0, 8))

        self.headline = tk.Label(
            self.top_frame,
            text="Your account.\nYour space.",
            font=FONT_HERO,
            fg=COLOR_INK,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            anchor="w",
        )
        self.headline.pack(anchor="w", pady=(0, 8))

        self.narrative_label = tk.Label(
            self.top_frame,
            text=(
                "A private desktop application for managing "
                "your account and credentials locally."
            ),
            font=FONT_BODY,
            fg=COLOR_CHARCOAL,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            wraplength=230,
            anchor="w",
        )
        self.narrative_label.pack(anchor="w")

        # 1C. Lower Information Sections (Restrained Specifications)
        self.spec_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        self.spec_frame.pack(fill="x", padx=24, pady=(14, 0))

        create_hairline(self.spec_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x")

        # Section 01
        self.r1 = tk.Frame(self.spec_frame, bg=COLOR_PANEL_LEFT)
        self.r1.pack(fill="x", pady=(6, 5))

        tk.Label(
            self.r1,
            text="01 — LOCAL STORAGE",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        ).pack(anchor="w")

        self.spec1_desc = tk.Label(
            self.r1,
            text="Your account information stays on this device.",
            font=FONT_CAPTION,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            wraplength=230,
            anchor="w",
        )
        self.spec1_desc.pack(anchor="w", pady=(1, 0))

        create_hairline(self.spec_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x")

        # Section 02
        self.r2 = tk.Frame(self.spec_frame, bg=COLOR_PANEL_LEFT)
        self.r2.pack(fill="x", pady=(6, 5))

        tk.Label(
            self.r2,
            text="02 — PASSWORD PROTECTION",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        ).pack(anchor="w")

        self.spec2_desc = tk.Label(
            self.r2,
            text="Passwords are stored as securely derived hashes.",
            font=FONT_CAPTION,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            wraplength=230,
            anchor="w",
        )
        self.spec2_desc.pack(anchor="w", pady=(1, 0))

        create_hairline(self.spec_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x")

        # Dynamic layout listener: adjusts padding, font size, and wraplength responsively
        def _on_left_pane_resize(event):
            if event.widget != left_pane:
                return
            pw = event.width
            ph = event.height

            # Responsive horizontal & vertical paddings
            pad_x = int(max(24, min(48, (pw - 280) * 0.07 + 24)))
            pad_top = int(max(14, min(64, (ph - 500) * 0.12 + 14)))
            pad_gap = int(max(10, min(48, (ph - 500) * 0.09 + 10)))

            self.top_frame.pack_configure(padx=pad_x, pady=(pad_top, 0))
            self.spec_frame.pack_configure(padx=pad_x, pady=(pad_gap, 0))
            self.bottom_frame.pack_configure(padx=pad_x, pady=(0, 14 if ph < 550 else 18))

            spec_pady = (5, 4) if ph < 550 else (8, 6)
            self.r1.pack_configure(pady=spec_pady)
            self.r2.pack_configure(pady=spec_pady)

            # Responsive non-clipping headline font:
            # At 720x500 (pw ~288): 22pt bold (190px fits safely in 240px container)
            # At 840x580 (pw ~336): 26pt bold
            # At 1536x864 (pw ~614): 30pt bold
            if pw < 310:
                h_font = ("Segoe UI", 22, "bold")
            elif pw < 450:
                h_font = ("Segoe UI", 26, "bold")
            else:
                h_font = ("Segoe UI", 30, "bold")
            self.headline.configure(font=h_font)

            # Responsive text wrap: uses 380-440px on large viewports
            wrap_w = min(430, max(220, pw - pad_x * 2))
            self.narrative_label.configure(wraplength=wrap_w)
            self.spec1_desc.configure(wraplength=wrap_w)
            self.spec2_desc.configure(wraplength=wrap_w)

        left_pane.bind("<Configure>", _on_left_pane_resize)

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

        # Responsive Form Container Frame (Clamped to 480-500px, centered)
        self.form_frame = tk.Frame(right_pane, bg=COLOR_SURFACE)
        self.form_frame.place(relx=0.5, rely=0.5, anchor="center", width=360)

        def _on_right_pane_resize(event):
            if event.widget != right_pane:
                return
            # Clamps to ~490px on wide viewports, scales down smoothly
            target_w = min(490, max(320, event.width - 64))
            self.form_frame.place_configure(width=target_w)

        right_pane.bind("<Configure>", _on_right_pane_resize)

        # 3A. Subtle Editorial Identifier
        editorial_id = tk.Label(
            self.form_frame,
            text="ACCOUNT ACCESS / 01",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        editorial_id.pack(anchor="w", pady=(0, 2))

        # 3B. Form Header
        self.form_title = tk.Label(
            self.form_frame,
            text="Sign in.",
            font=FONT_DISPLAY_1,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        self.form_title.pack(fill="x", pady=(0, 2))

        form_subtitle = tk.Label(
            self.form_frame,
            text="Continue to your account.",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        form_subtitle.pack(fill="x", pady=(0, 10))

        divider_right = create_hairline(self.form_frame, orient="horizontal", color=COLOR_HAIRLINE)
        divider_right.pack(fill="x", pady=(0, 14))

        # 3C. Username Field (Height: 41px)
        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            self.form_frame,
            label_text="Username",
            placeholder="Enter your username",
            bg=COLOR_SURFACE,
        )
        self.user_frame.pack_configure(pady=(0, 10))

        # 3D. Password Field with integrated Show/Hide toggle (Height: 41px)
        self.password_helper = PasswordEntryHelper(
            self.form_frame,
            label_text="Password",
            placeholder="Enter your password",
            parent_bg=COLOR_SURFACE,
        )
        self.password_helper.container.pack_configure(pady=(0, 10))

        # 3E. Fixed 28px Inline Feedback Zone (No Layout Shift)
        self.banner = MessageBanner(
            self.form_frame,
            bg=COLOR_SURFACE,
            reserve_space=True,
        )
        self.banner.frame.pack_configure(pady=(0, 8))

        # 3F. Primary Action Button (Height: 43px)
        self.login_btn = ttk.Button(
            self.form_frame,
            text="Continue  →",
            style="Primary.TButton",
            command=self._handle_login_click,
            cursor="hand2",
        )
        self.login_btn.pack(fill="x", pady=(2, 12))

        # 3G. Secondary Action / Navigation to Signup
        signup_row = tk.Frame(self.form_frame, bg=COLOR_SURFACE)
        signup_row.pack(anchor="w", pady=(0, 0))

        signup_label = tk.Label(
            signup_row,
            text="New to the system?",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
        )
        signup_label.pack(side="left", padx=(0, 6))

        self.signup_link = tk.Button(
            signup_row,
            text="Create an account  →",
            relief="flat",
            bd=0,
            bg=COLOR_SURFACE,
            fg=COLOR_INDIGO,
            activebackground=COLOR_SURFACE,
            activeforeground=COLOR_INDIGO_HOVER,
            font=FONT_BODY_BOLD,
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
        """Authenticates user credentials against the SQLite database."""
        if str(self.login_btn.cget("state")) == "disabled":
            return

        username = self.user_var.get().strip()
        password = self.password_helper.get()

        if not username or not password:
            self.banner.show_error("Username and password are required.")
            if not username:
                self.user_entry.focus_set()
            else:
                self.password_helper.entry.focus_set()
            return

        # Prevent concurrent double submission
        self.login_btn.configure(state="disabled")
        self.update_idletasks()

        try:
            from auth_service import authenticate_user
            success, message, user_data, failure_reason = authenticate_user(
                username, password, db_path=getattr(self.app, "db_path", None)
            )

            if success and user_data:
                # Establish authenticated session
                self.app.session = {
                    "user_id": user_data["user_id"],
                    "username": user_data["username"],
                    "created_at": user_data["created_at"],
                    "previous_login_at": user_data["previous_login_at"],
                    "is_active": user_data["is_active"],
                    "session_started_at": user_data.get("session_started_at"),
                }
                # Clear credentials from GUI entry widgets and release local references.
                # Note: In CPython, immutable string objects cannot be explicitly zeroized in memory.
                self.password_helper.clear()
                self.user_var.set("")

                from ui.screens.dashboard import DashboardScreen
                self.app.show_screen(DashboardScreen)
            else:
                # Authentication failed: clear entry field and release references
                self.password_helper.clear()
                self.banner.show_error(message)
                self.password_helper.entry.focus_set()
        finally:
            if self.winfo_exists():
                self.login_btn.configure(state="normal")

    def _goto_signup(self) -> None:
        """Navigates to Signup screen."""
        from ui.screens.signup import SignupScreen
        self.app.show_screen(SignupScreen)
