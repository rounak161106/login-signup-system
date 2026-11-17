"""
Signup Screen for Desktop Application.
Editorial / Swiss-Inspired Desktop Utility (Asymmetric Split Architecture).

Provides:
- Asymmetric 38/62 split-pane composition.
- Left Pane: Live Password Policy Inspector, real-time 5-rule checklist
  synchronized with validators.py, security guidelines, and system baseline.
- Right Pane: Pure white registration workspace with subtle editorial identifier,
  hairline inputs (41px), independent Show/Hide toggles, real-time password
  strength percentage & progress meter, live password matching feedback,
  fixed-height inline notification zone (28px), authoritative Deep Indigo button (43px),
  and seamless navigation to Login.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Dict, Optional, Tuple
from auth_service import register_user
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
    COLOR_SEMANTIC_RED,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SURFACE,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_CAPTION,
    FONT_CAPTION_BOLD,
    FONT_DISPLAY_1,
    FONT_EYEBROW,
    FONT_SECTION,
)
from validators import calculate_password_strength, get_password_policy_status

if TYPE_CHECKING:
    from ui.app import App


class SignupScreen(ttk.Frame):
    """Screen 2: User Registration interface (Editorial 38/62 Architecture)."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._trace_ids: list = []

        # Asymmetric column layout: 38% left pane, 1px divider, 62% right pane
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=38, uniform="pane")  # Left Pane (38%)
        self.grid_columnconfigure(1, weight=0)                   # Hairline Divider
        self.grid_columnconfigure(2, weight=62, uniform="pane")  # Right Pane (62%)

        self._build_ui()

        # Bind lifecycle cleanup
        self.bind("<Destroy>", self._cleanup_traces)

    def _build_ui(self) -> None:
        """Constructs the editorial split-pane layout and interactive widgets."""
        # =============================================================
        # 1. LEFT PANE: Live Policy Inspector & Security Guidance (38%)
        # =============================================================
        left_pane = tk.Frame(self, bg=COLOR_PANEL_LEFT)
        left_pane.grid(row=0, column=0, sticky="nsew")
        self.left_pane = left_pane

        # 1A. Bottom System Baseline (Firmly grounded at bottom)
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
            text="Isolated credential storage",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_LIGHT,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        session_sub.pack(anchor="w", pady=(1, 0))

        # 1B. Upper Section: Product Identity & Narrative
        self.top_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        self.top_frame.pack(fill="x", padx=24, pady=(12, 0))

        product_id = tk.Label(
            self.top_frame,
            text="LOGIN AND SIGNUP SYSTEM",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        product_id.pack(anchor="w")

        policy_tag = tk.Label(
            self.top_frame,
            text="ACCOUNT SECURITY POLICY",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        policy_tag.pack(anchor="w", pady=(1, 4))

        sep_top = create_hairline(self.top_frame, orient="horizontal", color=COLOR_HAIRLINE)
        sep_top.pack(fill="x", pady=(0, 4))

        self.narrative_label = tk.Label(
            self.top_frame,
            text="A strong passphrase protects your credentials against unauthorized access.",
            font=FONT_BODY,
            fg=COLOR_CHARCOAL,
            bg=COLOR_PANEL_LEFT,
            justify="left",
            wraplength=230,
            anchor="w",
        )
        self.narrative_label.pack(anchor="w")

        # 1C. Live Password Requirements Checklist
        self.checklist_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        self.checklist_frame.pack(fill="x", padx=24, pady=(10, 0))

        checklist_header = tk.Label(
            self.checklist_frame,
            text="PASSWORD REQUIREMENTS",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        checklist_header.pack(anchor="w", pady=(0, 4))

        create_hairline(self.checklist_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x")

        # Five mandatory rules mapped from validators.py
        rules_def = [
            ("length", "At least 8 characters"),
            ("uppercase", "At least one uppercase letter (A-Z)"),
            ("lowercase", "At least one lowercase letter (a-z)"),
            ("digit", "At least one number (0-9)"),
            ("special", "At least one special symbol (!@#$%^&*)"),
        ]

        self.checklist_rows: Dict[str, Dict[str, tk.Label]] = {}
        for key, text in rules_def:
            row = tk.Frame(self.checklist_frame, bg=COLOR_PANEL_LEFT)
            row.pack(fill="x", pady=(2, 2))

            icon = tk.Label(
                row,
                text="○",
                font=("Segoe UI", 9),
                fg=COLOR_SLATE_LIGHT,
                bg=COLOR_PANEL_LEFT,
                width=2,
                anchor="center",
            )
            icon.pack(side="left", padx=(0, 4))

            label = tk.Label(
                row,
                text=text,
                font=FONT_CAPTION,
                fg=COLOR_SLATE_MUTED,
                bg=COLOR_PANEL_LEFT,
                anchor="w",
            )
            label.pack(side="left")

            create_hairline(self.checklist_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x")

            self.checklist_rows[key] = {"icon": icon, "label": label, "frame": row}

        # 1D. Security Guidelines / Best Practices
        self.tips_frame = tk.Frame(left_pane, bg=COLOR_PANEL_LEFT)
        self.tips_frame.pack(fill="x", padx=24, pady=(8, 0))

        tips_header = tk.Label(
            self.tips_frame,
            text="SECURITY GUIDELINES",
            font=FONT_EYEBROW,
            fg=COLOR_INK,
            bg=COLOR_PANEL_LEFT,
            anchor="w",
        )
        tips_header.pack(anchor="w", pady=(0, 3))

        create_hairline(self.tips_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 4))

        tips_text = [
            "• Use a unique device passphrase.",
            "• Avoid obvious personal words.",
            "• Longer phrases increase entropy.",
        ]
        self.tip_labels = []
        for tip in tips_text:
            lbl = tk.Label(
                self.tips_frame,
                text=tip,
                font=FONT_CAPTION,
                fg=COLOR_SLATE_MUTED,
                bg=COLOR_PANEL_LEFT,
                anchor="w",
                justify="left",
                wraplength=230,
            )
            lbl.pack(anchor="w", pady=(1, 0))
            self.tip_labels.append(lbl)

        # Dynamic layout listener on left pane
        def _on_left_pane_resize(event):
            if event.widget != left_pane:
                return
            pw = event.width
            ph = event.height

            pad_x = int(max(20, min(44, (pw - 260) * 0.08 + 20)))
            pad_top = int(max(8, min(44, (ph - 500) * 0.10 + 8)))
            pad_gap = int(max(4, min(28, (ph - 500) * 0.07 + 4)))

            self.top_frame.pack_configure(padx=pad_x, pady=(pad_top, 0))
            self.checklist_frame.pack_configure(padx=pad_x, pady=(pad_gap, 0))
            self.tips_frame.pack_configure(padx=pad_x, pady=(pad_gap, 0))
            self.bottom_frame.pack_configure(padx=pad_x, pady=(0, 10 if ph < 550 else 18))

            wrap_w = min(400, max(210, pw - pad_x * 2))
            self.narrative_label.configure(wraplength=wrap_w)
            for tip_lbl in self.tip_labels:
                tip_lbl.configure(wraplength=wrap_w)

        left_pane.bind("<Configure>", _on_left_pane_resize)

        # =============================================================
        # 2. STRUCTURAL HAIRLINE DIVIDER (1px)
        # =============================================================
        divider_vert = create_hairline(self, orient="vertical", color=COLOR_HAIRLINE)
        divider_vert.grid(row=0, column=1, sticky="ns")

        # =============================================================
        # 3. RIGHT PANE: Registration Workspace (62%)
        # =============================================================
        right_pane = tk.Frame(self, bg=COLOR_SURFACE)
        right_pane.grid(row=0, column=2, sticky="nsew")
        self.right_pane = right_pane

        # Responsive Form Container Frame (Clamped to 480-500px, centered)
        self.form_frame = tk.Frame(right_pane, bg=COLOR_SURFACE)
        self.form_frame.place(relx=0.5, rely=0.5, anchor="center", width=360)

        # 3A. Subtle Editorial Identifier
        self.editorial_id = tk.Label(
            self.form_frame,
            text="ACCOUNT SETUP / 02",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        self.editorial_id.pack(anchor="w", pady=(0, 1))

        # 3B. Form Header
        self.form_title = tk.Label(
            self.form_frame,
            text="Create account.",
            font=FONT_DISPLAY_1,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        self.form_title.pack(fill="x", pady=(0, 1))

        self.form_subtitle = tk.Label(
            self.form_frame,
            text="Choose a username and create a secure password.",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        self.form_subtitle.pack(fill="x", pady=(0, 6))

        self.divider_right = create_hairline(self.form_frame, orient="horizontal", color=COLOR_HAIRLINE)
        self.divider_right.pack(fill="x", pady=(0, 8))

        # 3C. Username Field (Height: 41px)
        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            self.form_frame,
            label_text="Username",
            placeholder="Choose a unique username",
            bg=COLOR_SURFACE,
        )
        self.user_frame.pack_configure(pady=(0, 4))

        # 3D. Password Field with integrated Show/Hide toggle (Height: 41px)
        self.password_helper = PasswordEntryHelper(
            self.form_frame,
            label_text="Password",
            placeholder="Enter your password",
            parent_bg=COLOR_SURFACE,
        )
        self.password_helper.container.pack_configure(pady=(0, 2))

        # 3E. Password Strength Indicator (Numeric %, Label & Progress Canvas)
        self.strength_container = tk.Frame(self.form_frame, bg=COLOR_SURFACE)
        self.strength_container.pack(fill="x", pady=(0, 6))

        strength_header = tk.Frame(self.strength_container, bg=COLOR_SURFACE)
        strength_header.pack(fill="x")

        strength_title = tk.Label(
            strength_header,
            text="PASSWORD STRENGTH",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
        )
        strength_title.pack(side="left")

        self.strength_status = tk.Label(
            strength_header,
            text="Enter password",
            font=FONT_EYEBROW,
            fg=COLOR_SLATE_LIGHT,
            bg=COLOR_SURFACE,
        )
        self.strength_status.pack(side="right")

        # Hairline canvas progress bar
        self.strength_bar = tk.Canvas(
            self.strength_container,
            height=4,
            bg=COLOR_HAIRLINE,
            highlightthickness=0,
        )
        self.strength_bar.pack(fill="x", pady=(3, 0))
        self.strength_bar.bind("<Configure>", lambda _e: self._redraw_strength_bar())

        # 3F. Confirm Password Field with independent Show/Hide toggle & Integrated Match Status (Height: 41px)
        self.confirm_helper = PasswordEntryHelper(
            self.form_frame,
            label_text="Confirm Password",
            placeholder="Re-enter your password",
            parent_bg=COLOR_SURFACE,
        )
        self.confirm_helper.container.pack_configure(pady=(0, 2))

        # Re-organize confirm_helper label into header row with match_feedback on right
        self.confirm_helper.label.pack_forget()
        confirm_header = tk.Frame(self.confirm_helper.container, bg=COLOR_SURFACE)
        confirm_header.pack(fill="x", pady=(0, 3), before=self.confirm_helper.border_box)

        self.confirm_helper.label = tk.Label(
            confirm_header,
            text="Confirm Password",
            font=self.confirm_helper.label.cget("font"),
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        self.confirm_helper.label.pack(side="left")

        self.match_feedback = tk.Label(
            confirm_header,
            text="",
            font=FONT_CAPTION_BOLD,
            fg=COLOR_SURFACE,
            bg=COLOR_SURFACE,
            anchor="e",
        )
        self.match_feedback.pack(side="right")

        # 3G. Reserved Fixed-Height Inline Feedback Banner (24px, zero layout jump)
        self.banner = MessageBanner(
            self.form_frame,
            bg=COLOR_SURFACE,
            reserve_space=True,
        )
        self.banner.frame.configure(height=24)
        self.banner.frame.pack_configure(pady=(0, 6))

        # 3H. Primary Action Button (Height: 43px)
        self.signup_btn = ttk.Button(
            self.form_frame,
            text="Create account  →",
            style="Primary.TButton",
            command=self._handle_signup_click,
            cursor="hand2",
        )
        self.signup_btn.pack(fill="x", pady=(2, 8))

        # 3I. Secondary Navigation to Sign In
        login_row = tk.Frame(self.form_frame, bg=COLOR_SURFACE)
        login_row.pack(anchor="w", pady=(0, 0))

        login_label = tk.Label(
            login_row,
            text="Already have an account?",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_SURFACE,
        )
        login_label.pack(side="left", padx=(0, 6))

        self.login_link = tk.Button(
            login_row,
            text="Return to sign in  →",
            relief="flat",
            bd=0,
            bg=COLOR_SURFACE,
            fg=COLOR_INDIGO,
            activebackground=COLOR_SURFACE,
            activeforeground=COLOR_INDIGO_HOVER,
            font=FONT_BODY_BOLD,
            command=self._goto_login,
            cursor="hand2",
        )
        self.login_link.pack(side="left")

        # Responsive layout listener on right pane
        def _on_right_pane_resize(event):
            if event.widget != right_pane:
                return
            pw = event.width
            ph = event.height
            target_w = min(490, max(320, pw - 64))
            self.form_frame.place_configure(width=target_w)

            # Responsive typography and paddings
            if ph < 560:
                self.form_title.configure(font=("Segoe UI", 20, "bold"))
                self.editorial_id.pack_configure(pady=(0, 0))
                self.form_title.pack_configure(pady=(0, 0))
                self.form_subtitle.pack_configure(pady=(0, 2))
                self.divider_right.pack_configure(pady=(0, 4))
                self.user_frame.pack_configure(pady=(0, 2))
                self.password_helper.container.pack_configure(pady=(0, 2))
                self.strength_container.pack_configure(pady=(0, 3))
                self.confirm_helper.container.pack_configure(pady=(0, 2))
                self.banner.frame.configure(height=22)
                self.banner.frame.pack_configure(pady=(0, 4))
                self.signup_btn.pack_configure(pady=(2, 6))
            else:
                self.form_title.configure(font=FONT_DISPLAY_1)
                self.editorial_id.pack_configure(pady=(0, 1))
                self.form_title.pack_configure(pady=(0, 1))
                self.form_subtitle.pack_configure(pady=(0, 6))
                self.divider_right.pack_configure(pady=(0, 8))
                self.user_frame.pack_configure(pady=(0, 4))
                self.password_helper.container.pack_configure(pady=(0, 2))
                self.strength_container.pack_configure(pady=(0, 6))
                self.confirm_helper.container.pack_configure(pady=(0, 2))
                self.banner.frame.configure(height=24)
                self.banner.frame.pack_configure(pady=(0, 6))
                self.signup_btn.pack_configure(pady=(2, 8))

        right_pane.bind("<Configure>", _on_right_pane_resize)

        # 4. Live Reactive Listeners
        t1 = self.password_helper.entry_var.trace_add("write", self._on_password_changed)
        t2 = self.confirm_helper.entry_var.trace_add("write", self._on_confirm_changed)
        self._trace_ids.append((self.password_helper.entry_var, t1))
        self._trace_ids.append((self.confirm_helper.entry_var, t2))

        # 5. Fluid Keyboard Navigation
        self.user_entry.bind(
            "<Return>",
            lambda _e: self.password_helper.entry.focus_set(),
        )
        self.password_helper.entry.bind(
            "<Return>",
            lambda _e: self.confirm_helper.entry.focus_set(),
        )
        self.confirm_helper.entry.bind(
            "<Return>",
            lambda _e: self._handle_signup_click(),
        )

    def _cleanup_traces(self, _event=None) -> None:
        """Removes StringVar traces on widget destruction to prevent stale callbacks."""
        for var, trace_id in self._trace_ids:
            try:
                var.trace_remove("write", trace_id)
            except Exception:
                pass
        self._trace_ids.clear()

    def _on_password_changed(self, *args) -> None:
        """Evaluates password policy and calculates real-time strength."""
        if not self.winfo_exists():
            return

        password = self.password_helper.get()

        # 1. Update 5-rule policy checklist
        status = get_password_policy_status(password)
        for key, row in self.checklist_rows.items():
            if status[key]:
                row["icon"].configure(text="✓", fg=COLOR_SEMANTIC_GREEN)
                row["label"].configure(fg=COLOR_INK, font=FONT_CAPTION_BOLD)
            else:
                row["icon"].configure(text="○", fg=COLOR_SLATE_LIGHT)
                row["label"].configure(fg=COLOR_SLATE_MUTED, font=FONT_CAPTION)

        # 2. Update visual password strength
        if not password:
            self.strength_status.configure(
                text="Enter password",
                fg=COLOR_SLATE_LIGHT,
            )
            self._current_score = 0
            self._current_color = COLOR_HAIRLINE
            self.strength_bar.delete("all")
        else:
            score, label, color = calculate_password_strength(password)
            self._current_score = score
            self._current_color = color
            self.strength_status.configure(
                text=f"{label}  •  {score}%",
                fg=color,
            )
            self._redraw_strength_bar()

        # 3. Synchronize confirmation matching
        self._update_matching_status()

    def _on_confirm_changed(self, *args) -> None:
        """Validates real-time confirmation equality as user types."""
        if not self.winfo_exists():
            return
        self._update_matching_status()

    def _update_matching_status(self) -> None:
        """Compares exact characters of password and confirm fields."""
        password = self.password_helper.get()
        confirm = self.confirm_helper.get()

        if not password or not confirm:
            # Neutral / blank when either field is empty
            self.match_feedback.configure(text="", fg=COLOR_SURFACE)
        elif password == confirm:
            # Exact match
            self.match_feedback.configure(
                text="✓  Passwords match",
                fg=COLOR_SEMANTIC_GREEN,
            )
        else:
            # Mismatch
            self.match_feedback.configure(
                text="✕  Passwords do not match",
                fg=COLOR_SEMANTIC_RED,
            )

    def _redraw_strength_bar(self, _event=None) -> None:
        """Redraws the strength meter bar smoothly on canvas."""
        score = getattr(self, "_current_score", 0)
        color = getattr(self, "_current_color", COLOR_HAIRLINE)

        self.strength_bar.delete("all")
        if score <= 0:
            return

        width = self.strength_bar.winfo_width()
        if width <= 1:
            width = 300  # Fallback width if not rendered yet

        fill_width = max(4, int((score / 100.0) * width))
        self.strength_bar.create_rectangle(
            0, 0, fill_width, 4, fill=color, outline=""
        )

    def _handle_signup_click(self) -> None:
        """Validates inputs and invokes auth_service.register_user atomically."""
        self.banner.clear()

        # Read exact inputs without trimming passwords
        username = self.user_var.get()
        password = self.password_helper.get()
        confirm_password = self.confirm_helper.get()

        # Prevent concurrent duplicate submissions
        self.signup_btn.configure(state="disabled")
        self.update_idletasks()

        try:
            success, message = register_user(
                username,
                password,
                confirm_password,
                db_path=getattr(self.app, "db_path", None),
            )

            if not success:
                self.banner.show_error(message)
                self.signup_btn.configure(state="normal")

                # Contextual focus assistance
                msg_lower = message.lower()
                if "username" in msg_lower:
                    self.user_entry.focus_set()
                elif "match" in msg_lower:
                    self.confirm_helper.entry.focus_set()
                elif "password" in msg_lower:
                    self.password_helper.entry.focus_set()
            else:
                # Reset all fields and indicators
                self.user_var.set("")
                self.password_helper.set("")
                self.confirm_helper.set("")
                self.strength_bar.delete("all")
                self.strength_status.configure(
                    text="Enter password",
                    fg=COLOR_SLATE_LIGHT,
                )
                self.match_feedback.configure(text="", fg=COLOR_SURFACE)

                # Route to Login screen with verified registration banner
                from ui.screens.login import LoginScreen
                self.app.show_screen(
                    LoginScreen,
                    success_message="Account created successfully. Please log in.",
                )
        finally:
            if self.winfo_exists():
                self.signup_btn.configure(state="normal")

    def _goto_login(self) -> None:
        """Navigates back to the Login screen."""
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
