"""
Signup Screen for Desktop Application.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- User registration form layout.
- Username, Password, and Confirm Password fields with Show/Hide toggles.
- Real-time password strength meter placeholder bar.
- Visual password policy requirements checklist.
- Validation message banner.
- Navigation back to Login screen.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING
from auth_service import register_user
from ui.components import MessageBanner, PasswordEntryHelper, create_card, create_labeled_entry
from ui.theme import (
    COLOR_BORDER,
    COLOR_CARD,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    COLOR_TEXT_HEADING,
    COLOR_TEXT_MUTED,
    FONT_CARD_TITLE,
    FONT_LABEL,
    FONT_SMALL,
    FONT_TITLE,
)
from validators import calculate_password_strength

if TYPE_CHECKING:
    from ui.app import App


class SignupScreen(ttk.Frame):
    """Screen 2: User Registration interface."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app

        # Configure root grid weights for responsive centering
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self) -> None:
        """Constructs the centered registration card layout."""
        center_wrapper = ttk.Frame(self, style="TFrame")
        center_wrapper.grid(row=0, column=0, padx=20, pady=16)

        # 1. Branding Header
        brand_frame = ttk.Frame(center_wrapper, style="TFrame")
        brand_frame.pack(fill="x", pady=(0, 12))

        badge = ttk.Label(
            brand_frame,
            text="CSM 216 • REGISTRATION",
            style="BrandBadge.TLabel",
        )
        badge.pack(anchor="center", pady=(0, 6))

        title = ttk.Label(
            brand_frame,
            text="Create Your Account",
            style="Title.TLabel",
        )
        title.pack(anchor="center")

        subtitle = ttk.Label(
            brand_frame,
            text="Register a new secure account with strong credentials",
            style="Subtitle.TLabel",
        )
        subtitle.pack(anchor="center", pady=(2, 0))

        # 2. Card Container
        card_outer, card_inner = create_card(center_wrapper, padding=24)
        card_outer.pack(fill="x", ipadx=40)

        # Message Banner area
        self.banner = MessageBanner(card_inner)

        # Username Field
        self.user_frame, self.user_entry, self.user_var = create_labeled_entry(
            card_inner,
            label_text="Username",
            placeholder="Choose a unique username",
        )

        # Password Field with Show/Hide toggle
        self.password_helper = PasswordEntryHelper(
            card_inner,
            label_text="Password",
            placeholder="Create a strong password",
        )

        # Confirm Password Field with Show/Hide toggle
        self.confirm_helper = PasswordEntryHelper(
            card_inner,
            label_text="Confirm Password",
            placeholder="Re-enter your password",
        )

        # 3. Password Strength Meter Placeholder
        strength_frame = ttk.Frame(card_inner, style="Card.TFrame")
        strength_frame.pack(fill="x", pady=(0, 10))

        strength_header = ttk.Frame(strength_frame, style="Card.TFrame")
        strength_header.pack(fill="x")

        strength_label = ttk.Label(
            strength_header,
            text="Password Strength:",
            style="CardSubtitle.TLabel",
        )
        strength_label.pack(side="left")

        self.strength_status = ttk.Label(
            strength_header,
            text="Enter password",
            style="CardSubtitle.TLabel",
        )
        self.strength_status.pack(side="right")

        # Visual strength bar (canvas indicator)
        self.strength_bar = tk.Canvas(
            strength_frame,
            height=6,
            bg=COLOR_BORDER,
            highlightthickness=0,
        )
        self.strength_bar.pack(fill="x", pady=(4, 8))
        self.strength_bar.bind("<Configure>", lambda e: self._on_password_changed())

        # Real-time listener on password entry
        self.password_helper.entry_var.trace_add("write", self._on_password_changed)

        # 4. Password Policy Checklist Placeholder
        policy_frame = ttk.Frame(card_inner, style="Card.TFrame")
        policy_frame.pack(fill="x", pady=(0, 14))

        policy_text = (
            "• At least 8 characters long\n"
            "• Uppercase & lowercase letters\n"
            "• At least one number & one symbol"
        )
        policy_label = ttk.Label(
            policy_frame,
            text=policy_text,
            style="CardSubtitle.TLabel",
            justify="left",
        )
        policy_label.pack(anchor="w")

        # Primary Create Account Button
        self.signup_btn = ttk.Button(
            card_inner,
            text="Create Account",
            style="Primary.TButton",
            command=self._handle_signup_click,
            cursor="hand2",
        )
        self.signup_btn.pack(fill="x", pady=(4, 12))

        # Navigation back to Login
        login_row = ttk.Frame(card_inner, style="Card.TFrame")
        login_row.pack(anchor="center")

        login_label = ttk.Label(
            login_row,
            text="Already have an account?",
            style="Card.TLabel",
        )
        login_label.pack(side="left", padx=(0, 4))

        login_link = ttk.Button(
            login_row,
            text="Log In",
            style="Ghost.TButton",
            command=self._goto_login,
            cursor="hand2",
        )
        login_link.pack(side="left")

    def _on_password_changed(self, *args) -> None:
        """Real-time callback invoked whenever the user modifies the password field."""
        password = self.password_helper.get()

        if not password:
            self.strength_status.configure(
                text="Enter password",
                foreground=COLOR_TEXT_MUTED,
            )
            self.strength_bar.delete("all")
            return

        score, label, color = calculate_password_strength(password)
        self.strength_status.configure(text=f"{label} ({score}%)", foreground=color)

        # Redraw colored progress indicator on the canvas
        self.strength_bar.delete("all")
        width = self.strength_bar.winfo_width()
        if width <= 1:
            width = 300  # Fallback width if canvas is not yet drawn
        fill_width = max(4, int((score / 100.0) * width))
        self.strength_bar.create_rectangle(
            0, 0, fill_width, 6, fill=color, outline=""
        )

    def _handle_signup_click(self) -> None:
        """Processes user registration via auth_service."""
        self.banner.clear()

        username = self.user_var.get().strip()
        password = self.password_helper.get()
        confirm_password = self.confirm_helper.get()

        # Disable button during processing
        self.signup_btn.configure(state="disabled")
        self.update_idletasks()

        try:
            success, message = register_user(username, password, confirm_password)

            if not success:
                self.banner.show_error(message)
                self.signup_btn.configure(state="normal")
            else:
                # Clear sensitive entry fields
                self.user_var.set("")
                self.password_helper.set("")
                self.confirm_helper.set("")
                self.strength_bar.delete("all")
                self.strength_status.configure(
                    text="Enter password",
                    foreground=COLOR_TEXT_MUTED,
                )

                # Route to Login screen with success message
                from ui.screens.login import LoginScreen
                self.app.show_screen(
                    LoginScreen,
                    success_message="Account created successfully. Please log in.",
                )
        finally:
            # Re-enable button if still on the Signup screen
            if self.winfo_exists():
                self.signup_btn.configure(state="normal")

    def _goto_login(self) -> None:
        """Navigates back to the Login screen."""
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
