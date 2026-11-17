"""Keystone visual system — a tactile, editorial desktop identity console."""

import tkinter as tk
from tkinter import ttk

# Core surfaces
COLOR_CANVAS = "#F0EFE7"       # warm mineral paper
COLOR_SURFACE = "#FBFAF5"      # porcelain
COLOR_SURFACE_ALT = "#E7E7DC"
COLOR_PANEL_LEFT = "#171D18"   # graphite / auth rail
COLOR_PANEL_ALT = "#222B22"
COLOR_DARK = "#171D18"
COLOR_DARK_RAISED = "#202820"
COLOR_DARK_LINE = "#39443A"

# Brand and interaction
COLOR_ACCENT = "#D5F56D"       # electric citron
COLOR_ACCENT_HOVER = "#E2FF8B"
COLOR_ACCENT_DARK = "#9EBE48"
COLOR_PRIMARY = COLOR_DARK
COLOR_PRIMARY_HOVER = "#2B352B"
COLOR_PRIMARY_ACTIVE = "#0F140F"
COLOR_FOCUS_RING = "#8BAE3E"
COLOR_INDIGO = "#3C4D2E"       # compatibility alias, now moss
COLOR_INDIGO_HOVER = "#52683A"
COLOR_INDIGO_ACTIVE = "#28351E"
COLOR_INDIGO_TINT = "#E7EED7"

# Typography and structure
COLOR_INK = "#20251F"
COLOR_CHARCOAL = "#3E463D"
COLOR_SLATE_MUTED = "#747B70"
COLOR_SLATE_LIGHT = "#9A9F93"
COLOR_HAIRLINE = "#DCDDD3"
COLOR_HAIRLINE_DARK = "#C8CCC0"
COLOR_BORDER = COLOR_HAIRLINE
COLOR_INPUT_BG = "#FFFFFF"
COLOR_ROW_ALT = "#F3F3EC"

# Semantic states
COLOR_SEMANTIC_GREEN = "#347B55"
COLOR_SEMANTIC_GREEN_BG = "#E5F1E8"
COLOR_SEMANTIC_RED = "#B14B43"
COLOR_SEMANTIC_RED_BG = "#F7E9E5"
COLOR_SEMANTIC_AMBER = "#A66A2F"
COLOR_SEMANTIC_BLUE = "#426C8E"
COLOR_INFO_BG = "#EAF0DF"
COLOR_SUCCESS = COLOR_SEMANTIC_GREEN
COLOR_ERROR = COLOR_SEMANTIC_RED
COLOR_SUCCESS_BG = COLOR_SEMANTIC_GREEN_BG
COLOR_ERROR_BG = COLOR_SEMANTIC_RED_BG
COLOR_BADGE_BG = COLOR_INDIGO_TINT

# Backward-compatible names retained for any external screen extensions.
COLOR_BG = COLOR_CANVAS
COLOR_CARD = COLOR_SURFACE
COLOR_TEXT_HEADING = COLOR_INK
COLOR_TEXT_BODY = COLOR_CHARCOAL
COLOR_TEXT_MUTED = COLOR_SLATE_MUTED

FONT_FAMILY = "Segoe UI"
FONT_FAMILY_MONO = "Consolas"
FONT_HERO = (FONT_FAMILY, 32, "bold")
FONT_DISPLAY_1 = (FONT_FAMILY, 27, "bold")
FONT_DISPLAY_2 = (FONT_FAMILY, 20, "bold")
FONT_SECTION = (FONT_FAMILY, 11, "bold")
FONT_SUBHEADING = (FONT_FAMILY, 13, "bold")
FONT_FIELD_LABEL = (FONT_FAMILY, 9, "bold")
FONT_BODY = (FONT_FAMILY, 10, "normal")
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")
FONT_BUTTON = (FONT_FAMILY, 10, "bold")
FONT_CAPTION = (FONT_FAMILY, 9, "normal")
FONT_CAPTION_BOLD = (FONT_FAMILY, 9, "bold")
FONT_SMALL = (FONT_FAMILY, 8, "normal")
FONT_EYEBROW = (FONT_FAMILY, 8, "bold")
FONT_MONO = (FONT_FAMILY_MONO, 9, "normal")
FONT_CODE = FONT_MONO
FONT_TITLE = FONT_DISPLAY_1
FONT_CARD_TITLE = FONT_DISPLAY_2
FONT_HEADING = FONT_SUBHEADING
FONT_LABEL = FONT_FIELD_LABEL


def setup_theme(root: tk.Tk) -> ttk.Style:
    """Configure native ttk widgets to match the Keystone design tokens."""
    root.configure(bg=COLOR_CANVAS)
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")

    style.configure("TFrame", background=COLOR_CANVAS)
    style.configure("TLabel", background=COLOR_CANVAS, foreground=COLOR_CHARCOAL, font=FONT_BODY)
    style.configure(
        "Primary.TButton", background=COLOR_DARK, foreground=COLOR_ACCENT,
        font=FONT_BUTTON, padding=(18, 10), borderwidth=0, relief="flat",
    )
    style.map(
        "Primary.TButton",
        background=[("disabled", "#D8D9D0"), ("pressed", COLOR_PRIMARY_ACTIVE), ("active", COLOR_PRIMARY_HOVER)],
        foreground=[("disabled", "#888D81")],
    )
    style.configure(
        "Secondary.TButton", background=COLOR_SURFACE, foreground=COLOR_INK,
        font=FONT_BUTTON, padding=(14, 8), borderwidth=1, relief="solid",
    )
    style.map("Secondary.TButton", background=[("pressed", COLOR_SURFACE_ALT), ("active", "#FFFFFF")])
    style.configure(
        "Danger.TButton", background=COLOR_SEMANTIC_RED_BG, foreground=COLOR_SEMANTIC_RED,
        font=FONT_BUTTON, padding=(12, 7), borderwidth=0, relief="flat",
    )
    style.configure(
        "Ghost.TButton", background=COLOR_SURFACE, foreground=COLOR_INK,
        font=FONT_BODY_BOLD, padding=(8, 6), borderwidth=0, relief="flat",
    )
    style.map("Ghost.TButton", background=[("active", COLOR_SURFACE_ALT)])

    style.configure(
        "TEntry", fieldbackground=COLOR_INPUT_BG, foreground=COLOR_INK,
        padding=(10, 9), bordercolor=COLOR_HAIRLINE_DARK, lightcolor=COLOR_HAIRLINE_DARK,
        darkcolor=COLOR_HAIRLINE_DARK, insertcolor=COLOR_INK,
    )
    style.map("TEntry", bordercolor=[("focus", COLOR_FOCUS_RING)])
    style.configure(
        "Treeview", background=COLOR_SURFACE, fieldbackground=COLOR_SURFACE,
        foreground=COLOR_INK, rowheight=38, borderwidth=0, font=FONT_BODY,
    )
    style.configure(
        "Treeview.Heading", background=COLOR_DARK, foreground=COLOR_ACCENT,
        font=FONT_FIELD_LABEL, padding=(10, 10), relief="flat",
    )
    style.map("Treeview", background=[("selected", COLOR_INDIGO_TINT)], foreground=[("selected", COLOR_INK)])
    style.configure("Vertical.TScrollbar", background=COLOR_SURFACE_ALT, troughcolor=COLOR_CANVAS, borderwidth=0, arrowsize=12)
    style.configure("TCombobox", padding=(8, 7), fieldbackground=COLOR_SURFACE, background=COLOR_SURFACE)
    return style
