"""
Reusable UI helper components for consistent desktop styling.
Editorial / Swiss-Inspired Desktop Utility theme.

Provides:
- Card frame generator with 1px hairline borders.
- Editorial labeled entry field with hairline border and focus states.
- PasswordEntryHelper with integrated inline Show/Hide toggle.
- MessageBanner with fixed vertical allocation to prevent layout shifting.
- Hairline divider helper.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Tuple
from ui.theme import (
    COLOR_BORDER,
    COLOR_CARD,
    COLOR_CHARCOAL,
    COLOR_ERROR,
    COLOR_FOCUS_RING,
    COLOR_HAIRLINE,
    COLOR_HAIRLINE_DARK,
    COLOR_INDIGO,
    COLOR_INDIGO_TINT,
    COLOR_INFO_BG,
    COLOR_INK,
    COLOR_INPUT_BG,
    COLOR_PRIMARY,
    COLOR_SEMANTIC_GREEN,
    COLOR_SEMANTIC_GREEN_BG,
    COLOR_SEMANTIC_RED,
    COLOR_SEMANTIC_RED_BG,
    COLOR_SLATE_LIGHT,
    COLOR_SLATE_MUTED,
    COLOR_SUCCESS,
    COLOR_SURFACE,
    COLOR_TEXT_HEADING,
    COLOR_TEXT_MUTED,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_BUTTON,
    FONT_EYEBROW,
    FONT_FIELD_LABEL,
    FONT_LABEL,
    FONT_SECTION,
    FONT_SMALL,
)


def create_card(
    parent: tk.Widget,
    padding: int = 24,
) -> Tuple[tk.Frame, tk.Frame]:
    """
    Creates an elegant white card with a 1px hairline structural border.
    Returns:
    - outer_card: The styled border frame.
    - inner_content: The container frame with interior padding for children.
    """
    outer_card = tk.Frame(
        parent,
        bg=COLOR_SURFACE,
        highlightthickness=1,
        highlightbackground=COLOR_HAIRLINE,
    )

    inner_content = tk.Frame(outer_card, bg=COLOR_SURFACE)
    inner_content.pack(
        fill="both",
        expand=True,
        padx=padding,
        pady=padding,
    )

    return outer_card, inner_content


def create_hairline(
    parent: tk.Widget,
    orient: str = "horizontal",
    color: str = COLOR_HAIRLINE,
) -> tk.Frame:
    """Creates a 1px hairline structural divider."""
    if orient == "vertical":
        divider = tk.Frame(parent, bg=color, width=1)
    else:
        divider = tk.Frame(parent, bg=color, height=1)
    return divider


def create_labeled_entry(
    parent: tk.Widget,
    label_text: str,
    placeholder: str = "",
    bg: str = COLOR_SURFACE,
) -> Tuple[tk.Frame, tk.Entry, tk.StringVar]:
    """
    Creates a modern editorial single-line labeled text entry
    with a 1px hairline border and dynamic focus highlight.
    Returns: (container_frame, entry_widget, string_var).
    """
    container = tk.Frame(parent, bg=bg)
    container.pack(fill="x", pady=(0, 14))

    label = tk.Label(
        container,
        text=label_text,
        font=FONT_FIELD_LABEL,
        fg=COLOR_INK,
        bg=bg,
        anchor="w",
    )
    label.pack(anchor="w", pady=(0, 6))

    border_box = tk.Frame(
        container,
        bg=COLOR_INPUT_BG,
        highlightthickness=1,
        highlightbackground=COLOR_HAIRLINE_DARK,
    )
    border_box.pack(fill="x")

    var = tk.StringVar()
    entry = tk.Entry(
        border_box,
        textvariable=var,
        font=("Segoe UI", 10),
        bg=COLOR_INPUT_BG,
        fg=COLOR_INK,
        relief="flat",
        bd=0,
        highlightthickness=0,
        insertbackground=COLOR_INK,
    )
    # Height target: 40-42 logical pixels
    entry.pack(fill="x", expand=True, padx=12, pady=7)

    # Dynamic focus border ring
    def _on_focus_in(_event):
        border_box.configure(highlightbackground=COLOR_FOCUS_RING)

    def _on_focus_out(_event):
        border_box.configure(highlightbackground=COLOR_HAIRLINE_DARK)

    entry.bind("<FocusIn>", _on_focus_in, add="+")
    entry.bind("<FocusOut>", _on_focus_out, add="+")

    return container, entry, var


class PasswordEntryHelper:
    """
    Encapsulates a password entry with an integrated inline
    Show/Hide toggle button inside the hairline border box.
    """

    def __init__(
        self,
        parent: tk.Widget,
        label_text: str,
        placeholder: str = "",
        parent_bg: str = COLOR_SURFACE,
    ):
        self.parent_bg = parent_bg
        self.container = tk.Frame(parent, bg=self.parent_bg)
        self.container.pack(fill="x", pady=(0, 14))

        # Field Label
        self.label = tk.Label(
            self.container,
            text=label_text,
            font=FONT_FIELD_LABEL,
            fg=COLOR_INK,
            bg=self.parent_bg,
            anchor="w",
        )
        self.label.pack(anchor="w", pady=(0, 6))

        # Integrated hairline border box for Entry + Show/Hide button
        self.border_box = tk.Frame(
            self.container,
            bg=COLOR_INPUT_BG,
            highlightthickness=1,
            highlightbackground=COLOR_HAIRLINE_DARK,
        )
        self.border_box.pack(fill="x")

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            self.border_box,
            textvariable=self.entry_var,
            show="*",
            font=("Segoe UI", 10),
            bg=COLOR_INPUT_BG,
            fg=COLOR_INK,
            relief="flat",
            bd=0,
            highlightthickness=0,
            insertbackground=COLOR_INK,
        )
        # Height target: 40-42 logical pixels
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 4), pady=7)

        self.is_visible = False
        self.toggle_btn = tk.Button(
            self.border_box,
            text="Show",
            relief="flat",
            bd=0,
            bg=COLOR_INPUT_BG,
            fg="#475569",
            activebackground="#F1F5F9",
            activeforeground=COLOR_INK,
            font=("Segoe UI", 9, "bold"),
            command=self.toggle_visibility,
            cursor="hand2",
            padx=8,
            pady=2,
        )
        self.toggle_btn.pack(side="right", padx=(0, 6), pady=2)

        # Dynamic focus border ring
        def _on_focus_in(_event):
            self.border_box.configure(highlightbackground=COLOR_FOCUS_RING)

        def _on_focus_out(_event):
            self.border_box.configure(highlightbackground=COLOR_HAIRLINE_DARK)

        self.entry.bind("<FocusIn>", _on_focus_in, add="+")
        self.entry.bind("<FocusOut>", _on_focus_out, add="+")

    def toggle_visibility(self) -> None:
        """Toggles between masked '*' and visible plaintext."""
        self.is_visible = not self.is_visible
        if self.is_visible:
            self.entry.configure(show="")
            self.toggle_btn.configure(text="Hide")
        else:
            self.entry.configure(show="*")
            self.toggle_btn.configure(text="Show")

    def get(self) -> str:
        """Returns current password value without trimming."""
        return self.entry_var.get()

    def set(self, value: str) -> None:
        """Sets password value programmatically."""
        self.entry_var.set(value)

    def clear(self) -> None:
        """
        Clears the widget entry text and resets the associated StringVar.
        Note: This clears GUI widget text and releases references, but in CPython
        immutable string objects cannot be explicitly zeroized in memory buffers.
        """
        self.entry_var.set("")


class MessageBanner:
    """
    Inline message banner with reserved vertical height to eliminate
    cumulative layout shift when validation feedback appears.
    """

    def __init__(
        self,
        parent: tk.Widget,
        bg: str = COLOR_SURFACE,
        reserve_space: bool = False,
    ):
        self.parent_bg = bg
        self.reserve_space = reserve_space

        self.frame = tk.Frame(
            parent,
            bg=self.parent_bg,
            highlightthickness=0,
            height=28 if reserve_space else 0,
        )
        if reserve_space:
            self.frame.pack_propagate(False)
            self.frame.pack(fill="x", pady=(0, 10))

        self.label = tk.Label(
            self.frame,
            text="",
            font=FONT_SMALL,
            anchor="w",
            padx=8,
            pady=4,
            bg=self.parent_bg,
            fg=self.parent_bg,
        )
        self.label.pack(fill="both", expand=True)

        if not reserve_space:
            self.frame.pack_forget()

    def show_error(self, message: str) -> None:
        """Displays a validation or error notification banner."""
        self.frame.configure(bg=COLOR_SEMANTIC_RED_BG)
        self.label.configure(
            text=f"•  {message}",
            bg=COLOR_SEMANTIC_RED_BG,
            fg=COLOR_SEMANTIC_RED,
        )
        if not self.reserve_space and not self.frame.winfo_ismapped():
            self.frame.pack(fill="x", pady=(0, 10))

    def show_success(self, message: str) -> None:
        """Displays a success notification banner."""
        self.frame.configure(bg=COLOR_SEMANTIC_GREEN_BG)
        self.label.configure(
            text=f"✓  {message}",
            bg=COLOR_SEMANTIC_GREEN_BG,
            fg=COLOR_SEMANTIC_GREEN,
        )
        if not self.reserve_space and not self.frame.winfo_ismapped():
            self.frame.pack(fill="x", pady=(0, 10))

    def show_info(self, message: str) -> None:
        """Displays an informational banner."""
        self.frame.configure(bg=COLOR_INFO_BG)
        self.label.configure(
            text=f"ℹ  {message}",
            bg=COLOR_INFO_BG,
            fg=COLOR_INDIGO,
        )
        if not self.reserve_space and not self.frame.winfo_ismapped():
            self.frame.pack(fill="x", pady=(0, 10))

    def clear(self) -> None:
        """Clears message text and resets background without shifting layout."""
        self.label.configure(text="", bg=self.parent_bg, fg=self.parent_bg)
        self.frame.configure(bg=self.parent_bg)
        if not self.reserve_space:
            self.frame.pack_forget()


def create_masthead(
    parent: tk.Widget,
    title: str = "LOGIN AND SIGNUP SYSTEM",
    eyebrow: Optional[str] = None,
    username: Optional[str] = None,
    back_text: Optional[str] = None,
    on_back: Optional[callable] = None,
    nav_links: Optional[list] = None,
    on_logout: Optional[callable] = None,
) -> tk.Frame:
    """
    Creates the canonical Editorial System Masthead & Navigation Bar.
    Height: ~50-52px, pure white surface (#FFFFFF) with a 1px bottom hairline.
    """
    masthead = tk.Frame(parent, bg=COLOR_SURFACE, height=52)
    masthead.pack(fill="x", side="top")
    masthead.pack_propagate(False)

    content = tk.Frame(masthead, bg=COLOR_SURFACE)
    content.pack(fill="both", expand=True, padx=24, pady=8)

    # Left Side: Navigation / Brand
    left_frame = tk.Frame(content, bg=COLOR_SURFACE)
    left_frame.pack(side="left", fill="y")

    if on_back:
        btn_text = back_text or "← Back"
        back_btn = tk.Button(
            left_frame,
            text=btn_text,
            font=FONT_FIELD_LABEL,
            fg=COLOR_INDIGO,
            bg=COLOR_SURFACE,
            activebackground="#F1F5F9",
            activeforeground=COLOR_INDIGO,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=on_back,
            padx=6,
            pady=2,
        )
        back_btn.pack(side="left", padx=(0, 10))

        sep = tk.Frame(left_frame, bg=COLOR_HAIRLINE, width=1, height=18)
        sep.pack(side="left", padx=(0, 10), fill="y", pady=4)

    brand_col = tk.Frame(left_frame, bg=COLOR_SURFACE)
    brand_col.pack(side="left", fill="y")

    if eyebrow:
        eyebrow_lbl = tk.Label(
            brand_col,
            text=eyebrow,
            font=FONT_EYEBROW,
            fg=COLOR_FOCUS_RING,
            bg=COLOR_SURFACE,
            anchor="w",
        )
        eyebrow_lbl.pack(anchor="w")

    brand_lbl = tk.Label(
        brand_col,
        text=title,
        font=FONT_EYEBROW if eyebrow else FONT_SECTION,
        fg=COLOR_INK,
        bg=COLOR_SURFACE,
        anchor="w",
    )
    brand_lbl.pack(anchor="w")

    # Right Side: User indicator, nav links, logout
    right_frame = tk.Frame(content, bg=COLOR_SURFACE)
    right_frame.pack(side="right", fill="y")

    # User indicator badge
    badge_user = username if (username and username != "—") else "Guest"
    badge_frame = tk.Frame(
        right_frame,
        bg=COLOR_INDIGO_TINT,
        highlightthickness=1,
        highlightbackground="#C7D2FE",
    )
    badge_frame.pack(side="left", padx=(0, 12), pady=2)

    user_lbl = tk.Label(
        badge_frame,
        text=f"👤  {badge_user}",
        font=FONT_EYEBROW,
        fg=COLOR_INDIGO,
        bg=COLOR_INDIGO_TINT,
        padx=8,
        pady=3,
    )
    user_lbl.pack()

    # Optional navigation action links
    if nav_links:
        for link_text, cmd in nav_links:
            nav_btn = tk.Button(
                right_frame,
                text=link_text,
                font=FONT_FIELD_LABEL,
                fg=COLOR_CHARCOAL,
                bg=COLOR_SURFACE,
                activebackground="#F1F5F9",
                activeforeground=COLOR_INK,
                relief="flat",
                bd=0,
                cursor="hand2",
                command=cmd,
                padx=8,
                pady=2,
            )
            nav_btn.pack(side="left", padx=(0, 6))

    if on_logout:
        logout_btn = tk.Button(
            right_frame,
            text="Sign Out",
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
            command=on_logout,
            padx=10,
            pady=3,
        )
        logout_btn.pack(side="left", padx=(4, 0))

    # Bottom hairline divider across entire window width
    bottom_line = tk.Frame(parent, bg=COLOR_HAIRLINE, height=1)
    bottom_line.pack(fill="x", side="top")

    return masthead


def create_key_value_row(
    parent: tk.Widget,
    label_text: str,
    value_text: str,
    status_color: Optional[str] = None,
    has_status_dot: bool = False,
    is_last: bool = False,
) -> Tuple[tk.Frame, tk.Label, tk.Label]:
    """
    Renders a structured key-value specification row with a 1px hairline divider.
    """
    row = tk.Frame(parent, bg=COLOR_SURFACE)
    row.pack(fill="x", pady=0)

    inner = tk.Frame(row, bg=COLOR_SURFACE)
    inner.pack(fill="x", pady=7)

    lbl = tk.Label(
        inner,
        text=label_text,
        font=FONT_FIELD_LABEL,
        fg=COLOR_SLATE_MUTED,
        bg=COLOR_SURFACE,
        anchor="w",
        width=20,
    )
    lbl.pack(side="left")

    val_container = tk.Frame(inner, bg=COLOR_SURFACE)
    val_container.pack(side="left", fill="x", expand=True)

    if has_status_dot:
        dot = tk.Label(
            val_container,
            text="●",
            font=("Segoe UI", 8),
            fg=status_color or COLOR_SEMANTIC_GREEN,
            bg=COLOR_SURFACE,
        )
        dot.pack(side="left", padx=(0, 6))

    val = tk.Label(
        val_container,
        text=value_text,
        font=FONT_BODY_BOLD if status_color else FONT_BODY,
        fg=status_color or COLOR_INK,
        bg=COLOR_SURFACE,
        anchor="w",
    )
    val.pack(side="left")

    if not is_last:
        sep = tk.Frame(row, bg=COLOR_HAIRLINE, height=1)
        sep.pack(fill="x")

    return row, lbl, val
