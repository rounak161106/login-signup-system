"""
Settings Screen for Desktop Application.
Editorial / Swiss-Inspired Desktop Utility theme.

Provides:
- Canonical System Masthead with 'Back to Overview' navigation and Sign Out.
- Two-column asymmetric layout (Profile Details 42% / Change Password 58%).
- Account Profile card with genuine session information and local logout.
- Change Password card with 3 independent Show/Hide password fields.
- Real-time password strength meter and live confirmation match indicator.
- Reserved fixed-height inline notification banner (zero layout jump).
- Transparent validation handling without fake success notifications.
"""

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional
from activity_service import format_local_timestamp
from ui.components import (
    MessageBanner,
    PasswordEntryHelper,
    create_card,
    create_hairline,
    create_key_value_row,
    create_masthead,
)
from ui.theme import (
    COLOR_CANVAS,
    COLOR_CHARCOAL,
    COLOR_FOCUS_RING,
    COLOR_HAIRLINE,
    COLOR_INDIGO,
    COLOR_INK,
    COLOR_SEMANTIC_AMBER,
    COLOR_SEMANTIC_GREEN,
    COLOR_SEMANTIC_RED,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SURFACE,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_CAPTION_BOLD,
    FONT_DISPLAY_2,
    FONT_EYEBROW,
    FONT_FIELD_LABEL,
    FONT_SECTION,
)
from validators import calculate_password_strength, validate_password

if TYPE_CHECKING:
    from ui.app import App


class SettingsScreen(ttk.Frame):
    """Screen 5: Account Settings interface (Editorial Layout)."""

    def __init__(self, parent: tk.Widget, app: "App", **kwargs):
        super().__init__(parent, style="TFrame")
        self.app = app
        self._trace_ids: list = []

        raw_username = self.app.session.get("username")
        self.has_session = bool(raw_username)
        self.username = raw_username if raw_username else "—"

        raw_created = self.app.session.get("created_at")
        self.created_at = format_local_timestamp(raw_created) if raw_created else "—"

        is_active = self.app.session.get("is_active")
        if is_active is not None:
            self.account_status = "Active" if is_active else "Locked / Inactive"
            self.status_color = COLOR_SEMANTIC_GREEN if is_active else COLOR_SEMANTIC_RED
        else:
            self.account_status = "—"
            self.status_color = COLOR_SLATE_MUTED

        self._build_ui()
        self.bind("<Destroy>", self._cleanup_traces)

    def _build_ui(self) -> None:
        """Constructs the settings screen layout."""
        # =============================================================
        # 1. SYSTEM MASTHEAD & NAVIGATION (Height: 52px, Hairline bottom)
        # =============================================================
        self.masthead = create_masthead(
            self,
            title="LOGIN AND SIGNUP SYSTEM",
            eyebrow="ACCOUNT PREFERENCES / 05",
            username=self.username if self.has_session else None,
            back_text="← Back to Overview",
            on_back=self._goto_dashboard,
            nav_links=[
                ("Activity Log →", self._goto_activity),
            ],
            on_logout=self._handle_logout,
        )

        # =============================================================
        # 2. MAIN CONTENT CANVAS
        # =============================================================
        self.canvas_frame = tk.Frame(self, bg=COLOR_CANVAS)
        self.canvas_frame.pack(fill="both", expand=True, padx=28, pady=(16, 20))

        # 2A. Page Header
        header_frame = tk.Frame(self.canvas_frame, bg=COLOR_CANVAS)
        header_frame.pack(fill="x", pady=(0, 14))

        eyebrow_lbl = tk.Label(
            header_frame,
            text="PREFERENCES & CREDENTIALS",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        eyebrow_lbl.pack(anchor="w")

        title_lbl = tk.Label(
            header_frame,
            text="Account Settings.",
            font=FONT_DISPLAY_2,
            fg=COLOR_INK,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        title_lbl.pack(anchor="w", pady=(1, 2))

        sub_lbl = tk.Label(
            header_frame,
            text="Review profile information and update your local master authentication password.",
            font=FONT_BODY,
            fg=COLOR_SLATE_MUTED,
            bg=COLOR_CANVAS,
            anchor="w",
        )
        sub_lbl.pack(anchor="w")

        create_hairline(header_frame, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(8, 0))

        # 2B. Two-Column Asymmetric Content Grid (42% / 58%)
        self.grid_frame = tk.Frame(self.canvas_frame, bg=COLOR_CANVAS)
        self.grid_frame.pack(fill="both", expand=True)
        self.grid_frame.grid_columnconfigure(0, weight=42, uniform="settings_col")
        self.grid_frame.grid_columnconfigure(1, weight=58, uniform="settings_col")

        # ------------------ LEFT CARD: Account Profile (42%) ------------
        profile_outer, profile_inner = create_card(self.grid_frame, padding=18)
        profile_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        prof_eyebrow = tk.Label(
            profile_inner,
            text="01 — ACCOUNT PROFILE",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        prof_eyebrow.pack(anchor="w")

        prof_title = tk.Label(
            profile_inner,
            text="Profile Details",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        prof_title.pack(anchor="w", pady=(1, 6))

        create_hairline(profile_inner, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 4))

        create_key_value_row(profile_inner, "Username", self.username)
        create_key_value_row(
            profile_inner,
            "Account Status",
            self.account_status,
            status_color=self.status_color,
            has_status_dot=(self.account_status != "—"),
        )
        create_key_value_row(profile_inner, "Member Since", self.created_at)
        create_key_value_row(profile_inner, "Storage Mode", "Local SQLite Storage")
        create_key_value_row(
            profile_inner,
            "Protection Policy",
            "Rate-limited Lockout Active",
            is_last=True,
        )

        logout_btn = tk.Button(
            profile_inner,
            text="Sign Out from Device",
            font=FONT_FIELD_LABEL,
            fg="#B91C1C",
            bg="#FEF2F2",
            activebackground="#FEE2E2",
            activeforeground="#991B1B",
            highlightthickness=1,
            highlightbackground="#FECACA",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._handle_logout,
            padx=12,
            pady=5,
        )
        logout_btn.pack(anchor="w", pady=(16, 0))

        # ------------------ RIGHT CARD: Change Password (58%) -----------
        pass_outer, pass_inner = create_card(self.grid_frame, padding=18)
        pass_outer.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        pass_eyebrow = tk.Label(
            pass_inner,
            text="02 — CREDENTIAL MANAGEMENT",
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        pass_eyebrow.pack(anchor="w")

        pass_title = tk.Label(
            pass_inner,
            text="Change Password",
            font=FONT_SECTION,
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        pass_title.pack(anchor="w", pady=(1, 6))

        create_hairline(pass_inner, orient="horizontal", color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 8))

        # 1. Current Password
        self.current_pass_helper = PasswordEntryHelper(
            pass_inner,
            label_text="Current Password",
            placeholder="Enter current password",
            parent_bg=COLOR_SURFACE,
        )
        self.current_pass_helper.container.pack_configure(pady=(0, 2))

        # 2. New Password
        self.new_pass_helper = PasswordEntryHelper(
            pass_inner,
            label_text="New Password",
            placeholder="Enter new strong password",
            parent_bg=COLOR_SURFACE,
        )
        self.new_pass_helper.container.pack_configure(pady=(0, 2))

        # 3. Real-Time Password Strength Meter
        self.strength_container = tk.Frame(pass_inner, bg=COLOR_SURFACE)
        self.strength_container.pack(fill="x", pady=(0, 6))

        strength_header = tk.Frame(self.strength_container, bg=COLOR_SURFACE)
        strength_header.pack(fill="x")

        strength_title = tk.Label(
            strength_header,
            text="NEW PASSWORD STRENGTH",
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

        self.strength_bar = tk.Canvas(
            self.strength_container,
            height=4,
            bg=COLOR_HAIRLINE,
            highlightthickness=0,
        )
        self.strength_bar.pack(fill="x", pady=(3, 0))
        self.strength_bar.bind("<Configure>", lambda _e: self._redraw_strength_bar())

        # 4. Confirm New Password with Integrated Match Status
        self.confirm_new_helper = PasswordEntryHelper(
            pass_inner,
            label_text="Confirm New Password",
            placeholder="Re-enter new password",
            parent_bg=COLOR_SURFACE,
        )
        self.confirm_new_helper.container.pack_configure(pady=(0, 2))

        # Replace standard label with header row containing match_feedback on right
        self.confirm_new_helper.label.pack_forget()
        confirm_header = tk.Frame(self.confirm_new_helper.container, bg=COLOR_SURFACE)
        confirm_header.pack(fill="x", pady=(0, 3), before=self.confirm_new_helper.border_box)

        self.confirm_new_helper.label = tk.Label(
            confirm_header,
            text="Confirm New Password",
            font=self.confirm_new_helper.label.cget("font"),
            fg=COLOR_INK,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        self.confirm_new_helper.label.pack(side="left")

        self.match_feedback = tk.Label(
            confirm_header,
            text="",
            font=FONT_CAPTION_BOLD,
            fg=COLOR_SURFACE,
            bg=COLOR_SURFACE,
            anchor="e",
        )
        self.match_feedback.pack(side="right")

        # 5. Inline Message Banner (Fixed 24px height)
        self.banner = MessageBanner(
            pass_inner,
            bg=COLOR_SURFACE,
            reserve_space=True,
        )
        self.banner.frame.configure(height=24)
        self.banner.frame.pack_configure(pady=(0, 6))

        # 6. Action Button
        self.update_btn = ttk.Button(
            pass_inner,
            text="Update Password  →",
            style="Primary.TButton",
            command=self._handle_update_password,
            cursor="hand2",
        )
        self.update_btn.pack(fill="x", pady=(2, 0))

        # 7. Reactive Listeners
        t1 = self.new_pass_helper.entry_var.trace_add("write", self._on_new_password_changed)
        t2 = self.confirm_new_helper.entry_var.trace_add("write", self._on_confirm_changed)
        self._trace_ids.append((self.new_pass_helper.entry_var, t1))
        self._trace_ids.append((self.confirm_new_helper.entry_var, t2))

        # 8. Fluid Keyboard Navigation
        self.current_pass_helper.entry.bind(
            "<Return>",
            lambda _e: self.new_pass_helper.entry.focus_set(),
        )
        self.new_pass_helper.entry.bind(
            "<Return>",
            lambda _e: self.confirm_new_helper.entry.focus_set(),
        )
        self.confirm_new_helper.entry.bind(
            "<Return>",
            lambda _e: self._handle_update_password(),
        )

    def _cleanup_traces(self, _event=None) -> None:
        """Removes registered variable traces on destruction to prevent leaks."""
        for var, tid in self._trace_ids:
            try:
                var.trace_remove("write", tid)
            except Exception:
                pass
        self._trace_ids.clear()

    def _on_new_password_changed(self, *args) -> None:
        """Updates strength meter and synchronizes confirmation matching."""
        if not self.winfo_exists():
            return

        password = self.new_pass_helper.get()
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

        self._update_matching_status()

    def _on_confirm_changed(self, *args) -> None:
        """Validates confirmation equality as user types."""
        if not self.winfo_exists():
            return
        self._update_matching_status()

    def _update_matching_status(self) -> None:
        """Compares exact characters of new password and confirm fields."""
        new_pwd = self.new_pass_helper.get()
        confirm = self.confirm_new_helper.get()

        if not new_pwd or not confirm:
            self.match_feedback.configure(text="", fg=COLOR_SURFACE)
        elif new_pwd == confirm:
            self.match_feedback.configure(
                text="✓  Passwords match",
                fg=COLOR_SEMANTIC_GREEN,
            )
        else:
            self.match_feedback.configure(
                text="✕  Passwords do not match",
                fg=COLOR_SEMANTIC_RED,
            )

    def _redraw_strength_bar(self, _event=None) -> None:
        """Renders the strength progress bar on the canvas."""
        score = getattr(self, "_current_score", 0)
        color = getattr(self, "_current_color", COLOR_HAIRLINE)

        self.strength_bar.delete("all")
        if score <= 0:
            return

        cw = self.strength_bar.winfo_width()
        if cw <= 1:
            cw = 240
        fill_w = max(4, int(cw * (score / 100.0)))
        self.strength_bar.create_rectangle(0, 0, fill_w, 4, fill=color, width=0)

    def _handle_update_password(self) -> None:
        """
        Validates the password change form and executes change_password service.
        """
        user_id = self.app.session.get("user_id")
        if not user_id:
            self.banner.show_error("No active user session found.")
            return

        current_pwd = self.current_pass_helper.get()
        new_pwd = self.new_pass_helper.get()
        confirm_pwd = self.confirm_new_helper.get()

        if not current_pwd:
            self.banner.show_error("Current password is required.")
            self.current_pass_helper.entry.focus_set()
            return

        if not new_pwd:
            self.banner.show_error("New password is required.")
            self.new_pass_helper.entry.focus_set()
            return

        if new_pwd != confirm_pwd:
            self.banner.show_error("Passwords do not match.")
            self.confirm_new_helper.entry.focus_set()
            return

        # Check policy via single source of truth in validators.py
        is_valid, missing_rules = validate_password(new_pwd)
        if not is_valid:
            if isinstance(missing_rules, list):
                rule_str = missing_rules[0] if missing_rules else "Must satisfy policy"
                self.banner.show_error(f"Password requirements not met: {rule_str}")
            else:
                self.banner.show_error(f"Password requirements not met: {missing_rules}")
            self.new_pass_helper.entry.focus_set()
            return

        # Prevent concurrent double submission
        self.update_btn.configure(state="disabled")
        self.update_idletasks()

        try:
            from auth_service import change_password
            success, msg = change_password(
                user_id,
                current_pwd,
                new_pwd,
                confirm_pwd,
                db_path=getattr(self.app, "db_path", None),
            )
            if success:
                self.banner.show_success(msg)
                # Clear GUI input fields and discard variable references
                self.current_pass_helper.clear()
                self.new_pass_helper.clear()
                self.confirm_new_helper.clear()
            else:
                self.banner.show_error(msg)
                if "current password" in msg.lower():
                    self.current_pass_helper.entry.focus_set()
                else:
                    self.new_pass_helper.entry.focus_set()
        finally:
            if self.winfo_exists():
                self.update_btn.configure(state="normal")

    def _goto_dashboard(self) -> None:
        """Navigates back to Dashboard screen."""
        from ui.screens.dashboard import DashboardScreen
        self.app.show_screen(DashboardScreen)

    def _goto_activity(self) -> None:
        """Navigates to Activity screen."""
        from ui.screens.activity import ActivityScreen
        self.app.show_screen(ActivityScreen)

    def _handle_logout(self) -> None:
        """Logs out and routes back to Login screen."""
        self.app.clear_session()
        from ui.screens.login import LoginScreen
        self.app.show_screen(LoginScreen)
