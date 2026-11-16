"""
Reusable UI helper components for consistent desktop styling.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Card frame generator.
- Labeled entry field with integrated Show/Hide password toggle.
- Feedback message banner for error/success/info notifications.
"""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional, Tuple
from ui.theme import (
    COLOR_BORDER,
    COLOR_CARD,
    COLOR_ERROR,
    COLOR_ERROR_BG,
    COLOR_INFO_BG,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    COLOR_SUCCESS_BG,
    COLOR_TEXT_HEADING,
    COLOR_TEXT_MUTED,
    FONT_LABEL,
    FONT_SMALL,
)


def create_card(
    parent: tk.Widget,
    padding: int = 24,
) -> Tuple[ttk.Frame, ttk.Frame]:
    """
    Creates an elegant, white card with a subtle border.
    Returns:
    - outer_card: The styled border frame.
    - inner_content: The container frame with padding for child widgets.
    """
    outer_card = ttk.Frame(parent, style="Card.TFrame")

    # Inner frame for interior margins/padding
    inner_content = ttk.Frame(outer_card, style="Card.TFrame")
    inner_content.pack(
        fill="both",
        expand=True,
        padx=padding,
        pady=padding,
    )

    return outer_card, inner_content


class PasswordEntryHelper:
    """Helper that encapsulates a password entry with an interactive Show/Hide toggle."""

    def __init__(
        self,
        parent: tk.Widget,
        label_text: str,
        placeholder: str = "",
    ):
        self.container = ttk.Frame(parent, style="Card.TFrame")
        self.container.pack(fill="x", pady=(0, 14))

        # Label
        self.label = ttk.Label(
            self.container,
            text=label_text,
            style="FieldLabel.TLabel",
        )
        self.label.pack(anchor="w", pady=(0, 4))

        # Input row container (holds Entry + Show/Hide toggle button)
        self.input_row = ttk.Frame(self.container, style="Card.TFrame")
        self.input_row.pack(fill="x")

        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(
            self.input_row,
            textvariable=self.entry_var,
            show="*",
            font=("Segoe UI", 10),
        )
        self.entry.pack(side="left", fill="x", expand=True)

        self.is_visible = False
        self.toggle_btn = ttk.Button(
            self.input_row,
            text="Show",
            style="Toggle.TButton",
            command=self.toggle_visibility,
            width=6,
        )
        self.toggle_btn.pack(side="right", padx=(6, 0))

    def toggle_visibility(self) -> None:
        """Toggles between hidden '*' mask and visible plaintext."""
        self.is_visible = not self.is_visible
        if self.is_visible:
            self.entry.configure(show="")
            self.toggle_btn.configure(text="Hide")
        else:
            self.entry.configure(show="*")
            self.toggle_btn.configure(text="Show")

    def get(self) -> str:
        """Returns the current string entered."""
        return self.entry_var.get()

    def set(self, value: str) -> None:
        """Sets the string programmatically."""
        self.entry_var.set(value)


def create_labeled_entry(
    parent: tk.Widget,
    label_text: str,
    placeholder: str = "",
) -> Tuple[ttk.Frame, ttk.Entry, tk.StringVar]:
    """
    Creates a standard single-line labeled text entry.
    Returns (container_frame, entry_widget, string_var).
    """
    container = ttk.Frame(parent, style="Card.TFrame")
    container.pack(fill="x", pady=(0, 14))

    label = ttk.Label(
        container,
        text=label_text,
        style="FieldLabel.TLabel",
    )
    label.pack(anchor="w", pady=(0, 4))

    var = tk.StringVar()
    entry = ttk.Entry(
        container,
        textvariable=var,
        font=("Segoe UI", 10),
    )
    entry.pack(fill="x")

    return container, entry, var


class MessageBanner:
    """
    Reusable message banner for displaying alert notifications
    (Errors in red, Success in green, Info in violet).
    """

    def __init__(self, parent: tk.Widget):
        self.frame = tk.Frame(parent, bg=COLOR_CARD, highlightthickness=0)
        self.label = tk.Label(
            self.frame,
            text="",
            font=FONT_SMALL,
            anchor="w",
            padx=10,
            pady=6,
        )
        self.label.pack(fill="x", expand=True)
        # Hidden by default until a message is posted
        self.frame.pack_forget()

    def show_error(self, message: str) -> None:
        """Displays a validation or authentication error banner."""
        self.frame.configure(bg=COLOR_ERROR_BG)
        self.label.configure(
            text=f"• {message}",
            bg=COLOR_ERROR_BG,
            fg=COLOR_ERROR,
        )
        self.frame.pack(fill="x", pady=(0, 14))

    def show_success(self, message: str) -> None:
        """Displays a success notification banner."""
        self.frame.configure(bg=COLOR_SUCCESS_BG)
        self.label.configure(
            text=f"✓ {message}",
            bg=COLOR_SUCCESS_BG,
            fg=COLOR_SUCCESS,
        )
        self.frame.pack(fill="x", pady=(0, 14))

    def show_info(self, message: str) -> None:
        """Displays an informational banner."""
        self.frame.configure(bg=COLOR_INFO_BG)
        self.label.configure(
            text=f"ℹ {message}",
            bg=COLOR_INFO_BG,
            fg=COLOR_PRIMARY,
        )
        self.frame.pack(fill="x", pady=(0, 14))

    def clear(self) -> None:
        """Hides the banner and clears message text."""
        self.label.configure(text="")
        self.frame.pack_forget()
