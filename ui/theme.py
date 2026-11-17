"""
Application-wide styling, theme configuration, and palette definitions.
Editorial / Swiss-Inspired Desktop Utility theme.

Provides:
- Canonical Editorial Slate & Deep Indigo color palette.
- Responsive typography scale (Segoe UI / Consolas).
- ttk.Style configuration based on the 'clam' theme.
- Backward-compatible aliases for existing screens.
"""

import tkinter as tk
from tkinter import ttk

# =====================================================================
# EDITORIAL PALETTE SPECIFICATION
# Direction 1: Editorial / Swiss-Inspired Desktop Utility
# =====================================================================
# Canvas and Surface tones
COLOR_CANVAS: str = "#F8FAFC"         # Warm Neutral Paper background
COLOR_SURFACE: str = "#FFFFFF"        # Crisp Pure White workspace & cards
COLOR_PANEL_LEFT: str = "#F8FAFC"     # Left architectural guidance pane
COLOR_PANEL_ALT: str = "#F1F5F9"      # Alternate subtle neutral fill

# Structural Hairlines & Borders
COLOR_HAIRLINE: str = "#E2E8F0"       # 1px Crisp structural dividers & borders
COLOR_HAIRLINE_DARK: str = "#CBD5E1"  # Form input default borders
COLOR_FOCUS_RING: str = "#4338CA"     # Active focus ring (Indigo 700)

# Typographic Hierarchy Tones
COLOR_INK: str = "#0F172A"            # Deep Ink Slate (Headings, display titles)
COLOR_CHARCOAL: str = "#334155"       # Neutral Charcoal (Body, instructions)
COLOR_SLATE_MUTED: str = "#64748B"    # Slate Grey (Subtitles, helper text)
COLOR_SLATE_LIGHT: str = "#94A3B8"    # Light Slate (Footers, disabled state)

# Action Tones (Restrained Deep Indigo)
COLOR_INDIGO: str = "#312E81"         # Primary button fill (Deep Indigo 900)
COLOR_INDIGO_HOVER: str = "#282566"   # Primary button hover
COLOR_INDIGO_ACTIVE: str = "#1E1B4B"  # Primary button pressed
COLOR_INDIGO_TINT: str = "#EEF2FF"    # Soft indigo tint for badges & selection

# Semantic Feedback Tones
COLOR_SEMANTIC_RED: str = "#B91C1C"       # Error red
COLOR_SEMANTIC_RED_BG: str = "#FEF2F2"    # Error light red fill
COLOR_SEMANTIC_GREEN: str = "#15803D"     # Success green
COLOR_SEMANTIC_GREEN_BG: str = "#F0FDF4"  # Success light green fill
COLOR_SEMANTIC_AMBER: str = "#D97706"     # Warning amber
COLOR_SEMANTIC_BLUE: str = "#2563EB"      # Informational blue

# =====================================================================
# BACKWARD COMPATIBILITY ALIASES
# Retained for existing screens (Signup, Dashboard, Activity, Settings)
# =====================================================================
COLOR_BG: str = COLOR_CANVAS
COLOR_CARD: str = COLOR_SURFACE
COLOR_PRIMARY: str = COLOR_INDIGO
COLOR_PRIMARY_HOVER: str = COLOR_INDIGO_HOVER
COLOR_PRIMARY_ACTIVE: str = COLOR_INDIGO_ACTIVE
COLOR_TEXT_HEADING: str = COLOR_INK
COLOR_TEXT_BODY: str = COLOR_CHARCOAL
COLOR_TEXT_MUTED: str = COLOR_SLATE_MUTED
COLOR_BORDER: str = COLOR_HAIRLINE
COLOR_SUCCESS: str = COLOR_SEMANTIC_GREEN
COLOR_ERROR: str = COLOR_SEMANTIC_RED
COLOR_SUCCESS_BG: str = COLOR_SEMANTIC_GREEN_BG
COLOR_ERROR_BG: str = COLOR_SEMANTIC_RED_BG
COLOR_INFO_BG: str = COLOR_INDIGO_TINT
COLOR_INPUT_BG: str = COLOR_SURFACE
COLOR_INPUT_BORDER: str = COLOR_HAIRLINE_DARK
COLOR_BADGE_BG: str = COLOR_INDIGO_TINT
COLOR_ROW_ALT: str = COLOR_CANVAS

# =====================================================================
# TYPOGRAPHY HIERARCHY
# =====================================================================
FONT_FAMILY: str = "Segoe UI"
FONT_FAMILY_MONO: str = "Consolas"

# Editorial Scale
FONT_HERO = (FONT_FAMILY, 28, "bold")          # Left headline ("Your account.\nYour space.")
FONT_DISPLAY_1 = (FONT_FAMILY, 28, "bold")     # Main screen titles ("Sign in.")
FONT_DISPLAY_2 = (FONT_FAMILY, 15, "bold")     # Section headers ("Account Overview")
FONT_SECTION = (FONT_FAMILY, 11, "bold")       # Left spec headers ("01 — LOCAL STORAGE")
FONT_SUBHEADING = (FONT_FAMILY, 12, "bold")    # Panel subheadings
FONT_FIELD_LABEL = (FONT_FAMILY, 9, "bold")    # Form field labels
FONT_BODY = (FONT_FAMILY, 10, "normal")        # Body text & general instructions
FONT_BODY_BOLD = (FONT_FAMILY, 10, "bold")     # Body text bold
FONT_BUTTON = (FONT_FAMILY, 10, "bold")        # Action buttons
FONT_CAPTION = (FONT_FAMILY, 9, "normal")      # Subtitles, captions, timestamps
FONT_CAPTION_BOLD = (FONT_FAMILY, 9, "bold")   # Captions bold
FONT_SMALL = (FONT_FAMILY, 9, "normal")        # Small helper text
FONT_EYEBROW = (FONT_FAMILY, 8, "bold")        # Metadata tags, eyebrows, indicators
FONT_MONO = (FONT_FAMILY_MONO, 9, "normal")    # Tabular monospace
FONT_CODE = (FONT_FAMILY_MONO, 9, "normal")    # Code/tech text

# Backward compatibility aliases
FONT_TITLE = FONT_DISPLAY_1
FONT_CARD_TITLE = FONT_DISPLAY_2
FONT_HEADING = FONT_SUBHEADING
FONT_LABEL = FONT_FIELD_LABEL


def setup_theme(root: tk.Tk) -> ttk.Style:
    """
    Configures application-wide ttk styles and widget appearances
    based on the Editorial Slate & Deep Indigo visual identity.
    """
    # 1. Root Window Background
    root.configure(bg=COLOR_CANVAS)

    # 2. Select 'clam' theme engine
    style = ttk.Style(root)
    available_themes = style.theme_names()
    if "clam" in available_themes:
        style.theme_use("clam")

    # 3. Base Frame Styles
    style.configure("TFrame", background=COLOR_CANVAS)
    style.configure("LeftPane.TFrame", background=COLOR_PANEL_LEFT)
    style.configure("RightPane.TFrame", background=COLOR_SURFACE)
    style.configure("Card.TFrame", background=COLOR_SURFACE)
    style.configure("Banner.TFrame", background=COLOR_SURFACE)

    # 4. Label Styles
    style.configure(
        "TLabel",
        background=COLOR_CANVAS,
        foreground=COLOR_TEXT_BODY,
        font=FONT_BODY,
    )
    style.configure(
        "Card.TLabel",
        background=COLOR_SURFACE,
        foreground=COLOR_TEXT_BODY,
        font=FONT_BODY,
    )
    style.configure(
        "CardHeading.TLabel",
        background=COLOR_SURFACE,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_CARD_TITLE,
    )
    style.configure(
        "CardSubtitle.TLabel",
        background=COLOR_SURFACE,
        foreground=COLOR_TEXT_MUTED,
        font=FONT_SMALL,
    )
    style.configure(
        "FieldLabel.TLabel",
        background=COLOR_SURFACE,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_FIELD_LABEL,
    )
    style.configure(
        "Title.TLabel",
        background=COLOR_CANVAS,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_DISPLAY_1,
    )
    style.configure(
        "Subtitle.TLabel",
        background=COLOR_CANVAS,
        foreground=COLOR_TEXT_MUTED,
        font=FONT_BODY,
    )
    style.configure(
        "BrandBadge.TLabel",
        background=COLOR_BADGE_BG,
        foreground=COLOR_PRIMARY,
        font=FONT_FIELD_LABEL,
        padding=(8, 4),
    )

    # 5. Button Styles
    # Primary Deep Indigo Action Button (Height target: 42-44px)
    style.configure(
        "Primary.TButton",
        background=COLOR_PRIMARY,
        foreground="#FFFFFF",
        font=FONT_BUTTON,
        padding=(16, 9),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[
            ("pressed", COLOR_PRIMARY_ACTIVE),
            ("active", COLOR_PRIMARY_HOVER),
            ("disabled", "#E2E8F0"),
        ],
        foreground=[
            ("disabled", "#94A3B8"),
        ],
    )

    # Secondary Outline Button
    style.configure(
        "Secondary.TButton",
        background=COLOR_SURFACE,
        foreground=COLOR_TEXT_BODY,
        font=FONT_BUTTON,
        padding=(14, 8),
        relief="solid",
        borderwidth=1,
    )
    style.map(
        "Secondary.TButton",
        background=[
            ("pressed", "#F1F5F9"),
            ("active", "#F8FAFC"),
        ],
    )

    # Danger Red Button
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
            ("active", "#991B1B"),
            ("pressed", "#7F1D1D"),
        ],
    )

    # Ghost / Link Navigation Button
    style.configure(
        "Ghost.TButton",
        background=COLOR_SURFACE,
        foreground=COLOR_PRIMARY,
        font=FONT_BODY_BOLD,
        padding=(6, 4),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Ghost.TButton",
        background=[
            ("active", "#F8FAFC"),
            ("pressed", "#F1F5F9"),
        ],
        foreground=[
            ("active", COLOR_PRIMARY_HOVER),
        ],
    )

    # Small Toggle Button
    style.configure(
        "Toggle.TButton",
        background=COLOR_SURFACE,
        foreground=COLOR_TEXT_MUTED,
        font=FONT_SMALL,
        padding=(6, 4),
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Toggle.TButton",
        background=[
            ("active", "#F1F5F9"),
            ("pressed", "#E2E8F0"),
        ],
    )

    # 6. Entry Fields (ttk default fallback)
    style.configure(
        "TEntry",
        fieldbackground=COLOR_INPUT_BG,
        foreground=COLOR_TEXT_HEADING,
        padding=(8, 6),
        relief="flat",
        borderwidth=1,
    )

    # 7. Treeview (Audit Log Table)
    style.configure(
        "Treeview",
        background=COLOR_SURFACE,
        fieldbackground=COLOR_SURFACE,
        foreground=COLOR_TEXT_BODY,
        font=FONT_BODY,
        rowheight=32,
        relief="flat",
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background=COLOR_CANVAS,
        foreground=COLOR_TEXT_HEADING,
        font=FONT_FIELD_LABEL,
        relief="flat",
        padding=(8, 6),
    )
    style.map(
        "Treeview",
        background=[("selected", COLOR_INDIGO_TINT)],
        foreground=[("selected", COLOR_TEXT_HEADING)],
    )

    # 8. Structural Separators
    style.configure(
        "TSeparator",
        background=COLOR_BORDER,
    )

    return style
