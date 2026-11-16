"""
Application-wide styling, theme configuration, and palette definitions.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Color palette constants (Light neutral canvas, deep violet accent).
- Responsive typography hierarchy.
- ttk.Style configuration based on the 'clam' theme.
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from config import (
    COLOR_BG,
    COLOR_BORDER,
    COLOR_CARD,
    COLOR_ERROR,
    COLOR_PRIMARY,
    COLOR_PRIMARY_ACTIVE,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    COLOR_TEXT_BODY,
    COLOR_TEXT_HEADING,
    COLOR_TEXT_MUTED,
)

# Additional UI accents and feedback tints
COLOR_SUCCESS_BG: str = "#DCFCE7"
COLOR_ERROR_BG: str = "#FEE2E2"
COLOR_INFO_BG: str = "#EDE7F6"
COLOR_INPUT_BG: str = "#FFFFFF"
COLOR_INPUT_BORDER: str = "#CBD5E1"
COLOR_BADGE_BG: str = "#EDE7F6"
COLOR_ROW_ALT: str = "#F8FAFC"

# =====================================================================
# TYPOGRAPHY HIERARCHY
# =====================================================================
FONT_FAMILY: str = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_CARD_TITLE = (FONT_FAMILY, 14, "bold")
FONT_HEADING = (FONT_FAMILY, 12, "bold")
FONT_LABEL = (FONT_FAMILY, 10, "bold")
FONT_BODY = (FONT_FAMILY, 10, "normal")
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_BUTTON = (FONT_FAMILY, 10, "bold")
FONT_SMALL = (FONT_FAMILY, 9, "normal")
FONT_CODE = ("Consolas", 9, "normal")


def setup_theme(root: tk.Tk) -> ttk.Style:
    """
    Configures application-wide ttk styles and widget appearances.
    Uses 'clam' theme as the clean, modern base.
    """
    # 1. Configure root window background
    root.configure(bg=COLOR_BG)

    # 2. Select 'clam' theme
    style = ttk.Style(root)
    available_themes = style.theme_names()
    if "clam" in available_themes:
        style.theme_use("clam")

    # 3. Base Frame Styles
    style.configure("TFrame", background=COLOR_BG)
    style.configure(
        "Card.TFrame",
        background=COLOR_CARD,
        relief="solid",
        borderwidth=1,
    )
    style.configure(
        "Banner.TFrame",
        background=COLOR_CARD,
        relief="flat",
    )

    # 4. Label Styles
    style.configure(
        "TLabel",
        background=COLOR_BG,
        foreground=COLOR_TEXT_BODY,
        font=FONT_BODY,
    )
    style.configure(
        "Card.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT_BODY,
        font=FONT_BODY,
    )
    style.configure(
        "CardHeading.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_CARD_TITLE,
    )
    style.configure(
        "CardSubtitle.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT_MUTED,
        font=FONT_SMALL,
    )
    style.configure(
        "FieldLabel.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_LABEL,
    )
    style.configure(
        "Title.TLabel",
        background=COLOR_BG,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_TITLE,
    )
    style.configure(
        "Subtitle.TLabel",
        background=COLOR_BG,
        foreground=COLOR_TEXT_MUTED,
        font=FONT_BODY,
    )
    style.configure(
        "BrandBadge.TLabel",
        background=COLOR_BADGE_BG,
        foreground=COLOR_PRIMARY,
        font=FONT_LABEL,
        padding=(8, 4),
    )

    # 5. Button Styles
    # Primary Violet Button
    style.configure(
        "Primary.TButton",
        background=COLOR_PRIMARY,
        foreground="#FFFFFF",
        font=FONT_BUTTON,
        padding=(16, 8),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[
            ("pressed", COLOR_PRIMARY_ACTIVE),
            ("active", COLOR_PRIMARY_HOVER),
            ("disabled", "#CBD5E1"),
        ],
        foreground=[
            ("disabled", "#94A3B8"),
        ],
    )

    # Secondary Outline Button
    style.configure(
        "Secondary.TButton",
        background=COLOR_CARD,
        foreground=COLOR_PRIMARY,
        font=FONT_BUTTON,
        padding=(14, 7),
        relief="solid",
        borderwidth=1,
    )
    style.map(
        "Secondary.TButton",
        background=[
            ("pressed", "#EDE7F6"),
            ("active", "#F5F3FF"),
        ],
    )

    # Danger Red Button (Logout / Deletions)
    style.configure(
        "Danger.TButton",
        background=COLOR_ERROR,
        foreground="#FFFFFF",
        font=FONT_BUTTON,
        padding=(12, 6),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Danger.TButton",
        background=[
            ("active", "#B91C1C"),
            ("pressed", "#991B1B"),
        ],
    )

    # Ghost / Text Navigation Button
    style.configure(
        "Ghost.TButton",
        background=COLOR_CARD,
        foreground=COLOR_PRIMARY,
        font=FONT_BODY_BOLD,
        padding=(6, 4),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Ghost.TButton",
        background=[
            ("active", "#F5F3FF"),
            ("pressed", "#EDE7F6"),
        ],
        foreground=[
            ("active", COLOR_PRIMARY_HOVER),
        ],
    )

    # Small Toggle Button (for Show/Hide password)
    style.configure(
        "Toggle.TButton",
        background="#F1F5F9",
        foreground=COLOR_TEXT_MUTED,
        font=FONT_SMALL,
        padding=(6, 4),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Toggle.TButton",
        background=[
            ("active", "#E2E8F0"),
            ("pressed", "#CBD5E1"),
        ],
    )

    # 6. Entry Fields
    style.configure(
        "TEntry",
        fieldbackground=COLOR_INPUT_BG,
        foreground=COLOR_TEXT_HEADING,
        padding=(8, 6),
        relief="solid",
        borderwidth=1,
    )

    # 7. Treeview (Audit Log Table)
    style.configure(
        "Treeview",
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
        foreground=COLOR_TEXT_BODY,
        font=FONT_BODY,
        rowheight=30,
        relief="flat",
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background="#F8FAFC",
        foreground=COLOR_TEXT_HEADING,
        font=FONT_LABEL,
        relief="flat",
        padding=(8, 6),
    )
    style.map(
        "Treeview",
        background=[("selected", "#EDE7F6")],
        foreground=[("selected", COLOR_TEXT_HEADING)],
    )

    # 8. Separator
    style.configure(
        "TSeparator",
        background=COLOR_BORDER,
    )

    return style
