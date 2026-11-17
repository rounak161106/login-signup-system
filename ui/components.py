"""Reusable Keystone UI primitives for a polished, responsive Tkinter app."""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Tuple

from ui.theme import (
    COLOR_ACCENT, COLOR_ACCENT_HOVER, COLOR_CANVAS, COLOR_CHARCOAL,
    COLOR_DARK, COLOR_DARK_LINE, COLOR_DARK_RAISED, COLOR_ERROR,
    COLOR_ERROR_BG, COLOR_FOCUS_RING, COLOR_HAIRLINE, COLOR_HAIRLINE_DARK,
    COLOR_INK, COLOR_INPUT_BG, COLOR_INFO_BG, COLOR_SEMANTIC_GREEN,
    COLOR_SEMANTIC_GREEN_BG, COLOR_SEMANTIC_RED, COLOR_SEMANTIC_RED_BG,
    COLOR_SLATE_LIGHT, COLOR_SLATE_MUTED, COLOR_SURFACE, COLOR_SURFACE_ALT, FONT_BODY,
    FONT_BODY_BOLD, FONT_BUTTON, FONT_CAPTION, FONT_CAPTION_BOLD,
    FONT_EYEBROW, FONT_FIELD_LABEL, FONT_SECTION,
)


def make_label(parent, text: str, *, size=10, color=COLOR_CHARCOAL, bg=COLOR_SURFACE,
               weight="normal", family="Segoe UI", anchor="w", justify="left",
               wraplength=None, padx=0, pady=0, **kwargs) -> tk.Label:
    font = (family, size, weight)
    options = dict(text=text, font=font, fg=color, bg=bg, anchor=anchor,
                   justify=justify, padx=padx, pady=pady, bd=0)
    if wraplength:
        options["wraplength"] = wraplength
    options.update(kwargs)
    return tk.Label(parent, **options)


def make_button(parent, text: str, command, *, variant="primary", padx=16, pady=9,
                font=FONT_BUTTON, anchor="center", width=None) -> tk.Button:
    palettes = {
        "primary": (COLOR_DARK, COLOR_ACCENT, COLOR_DARK_RAISED, COLOR_ACCENT_HOVER),
        "secondary": (COLOR_SURFACE, COLOR_INK, COLOR_SURFACE_ALT, COLOR_INK),
        "ghost": (COLOR_SURFACE, COLOR_INK, COLOR_SURFACE_ALT, COLOR_INK),
        "dark-ghost": (COLOR_DARK, "#E8EDE1", COLOR_DARK_RAISED, COLOR_ACCENT),
        "danger": (COLOR_SEMANTIC_RED_BG, COLOR_SEMANTIC_RED, "#F0DCD7", COLOR_SEMANTIC_RED),
    }
    bg, fg, active_bg, active_fg = palettes.get(variant, palettes["primary"])
    btn = tk.Button(
        parent, text=text, command=command, font=font, bg=bg, fg=fg,
        activebackground=active_bg, activeforeground=active_fg,
        relief="flat", bd=0, highlightthickness=0, cursor="hand2",
        padx=padx, pady=pady, anchor=anchor, takefocus=True,
    )
    if width is not None:
        btn.configure(width=width)
    return btn


def create_card(parent, padding=18, *, bg=COLOR_SURFACE, border=COLOR_HAIRLINE,
                accent=False) -> Tuple[tk.Frame, tk.Frame]:
    """A crisp card with a thin boundary and an optional citron edge marker."""
    outer = tk.Frame(parent, bg=bg, highlightthickness=1, highlightbackground=border)
    inner = tk.Frame(outer, bg=bg)
    inner.pack(fill="both", expand=True, padx=padding, pady=padding)
    if accent:
        marker = tk.Frame(outer, bg=COLOR_ACCENT, height=3)
        marker.place(x=0, y=0, relwidth=1)
    return outer, inner


def create_hairline(parent, orient="horizontal", color=COLOR_HAIRLINE):
    if orient == "vertical":
        return tk.Frame(parent, bg=color, width=1)
    return tk.Frame(parent, bg=color, height=1)


def create_labeled_entry(parent, label_text: str, placeholder: str = "", bg=COLOR_SURFACE):
    """A visible-label entry with a custom focus ring. Placeholder is intentionally not used."""
    container = tk.Frame(parent, bg=bg)
    label = make_label(container, label_text.upper(), size=8, color=COLOR_SLATE_MUTED,
                       bg=bg, weight="bold")
    label.pack(anchor="w", pady=(0, 6))
    border = tk.Frame(container, bg=COLOR_INPUT_BG, highlightthickness=1,
                      highlightbackground=COLOR_HAIRLINE_DARK)
    border.pack(fill="x")
    var = tk.StringVar()
    entry = tk.Entry(border, textvariable=var, font=("Segoe UI", 10), bg=COLOR_INPUT_BG,
                     fg=COLOR_INK, relief="flat", bd=0, highlightthickness=0,
                     insertbackground=COLOR_INK)
    entry.pack(fill="x", expand=True, padx=12, pady=10)
    entry.bind("<FocusIn>", lambda _e: border.configure(highlightbackground=COLOR_FOCUS_RING), add="+")
    entry.bind("<FocusOut>", lambda _e: border.configure(highlightbackground=COLOR_HAIRLINE_DARK), add="+")
    return container, entry, var


class PasswordEntryHelper:
    """Password input with a reveal toggle and consistent keyboard focus behavior."""
    def __init__(self, parent, label_text, placeholder="", parent_bg=COLOR_SURFACE):
        self.parent_bg = parent_bg
        self.container = tk.Frame(parent, bg=parent_bg)
        self.label = make_label(self.container, label_text.upper(), size=8,
                                color=COLOR_SLATE_MUTED, bg=parent_bg, weight="bold")
        self.label.pack(anchor="w", pady=(0, 6))
        self.border_box = tk.Frame(self.container, bg=COLOR_INPUT_BG,
                                   highlightthickness=1, highlightbackground=COLOR_HAIRLINE_DARK)
        self.border_box.pack(fill="x")
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(self.border_box, textvariable=self.entry_var, show="●",
                              font=("Segoe UI", 10), bg=COLOR_INPUT_BG, fg=COLOR_INK,
                              relief="flat", bd=0, highlightthickness=0,
                              insertbackground=COLOR_INK)
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 4), pady=10)
        self.is_visible = False
        self.toggle_btn = tk.Button(
            self.border_box, text="SHOW", font=("Segoe UI", 8, "bold"),
            fg=COLOR_SLATE_MUTED, bg=COLOR_INPUT_BG, activebackground=COLOR_INPUT_BG,
            activeforeground=COLOR_INK, relief="flat", bd=0, cursor="hand2",
            command=self.toggle_visibility, padx=10, pady=3, takefocus=True,
        )
        self.toggle_btn.pack(side="right", padx=(0, 5))
        self.entry.bind("<FocusIn>", lambda _e: self.border_box.configure(highlightbackground=COLOR_FOCUS_RING), add="+")
        self.entry.bind("<FocusOut>", lambda _e: self.border_box.configure(highlightbackground=COLOR_HAIRLINE_DARK), add="+")

    def toggle_visibility(self):
        self.is_visible = not self.is_visible
        self.entry.configure(show="" if self.is_visible else "●")
        self.toggle_btn.configure(text="HIDE" if self.is_visible else "SHOW")

    def get(self):
        return self.entry_var.get()

    def set(self, value: str):
        self.entry_var.set(value)

    def clear(self):
        self.entry_var.set("")


class MessageBanner:
    """Reserved-height, text-led feedback banner; status is never color-only."""
    def __init__(self, parent, bg=COLOR_SURFACE, reserve_space=False):
        self.parent_bg = bg
        self.reserve_space = reserve_space
        self.frame = tk.Frame(parent, bg=bg, height=22 if reserve_space else 0,
                              highlightthickness=0)
        if reserve_space:
            self.frame.pack_propagate(False)
            self.frame.pack(fill="x", pady=(0, 4))
        self.label = tk.Label(self.frame, text="", font=FONT_CAPTION, anchor="w",
                              padx=9, pady=4, bg=bg, fg=bg, wraplength=520,
                              justify="left")
        self.label.pack(fill="both", expand=True)
        if not reserve_space:
            self.frame.pack_forget()

    def _show(self, text, bg, fg, prefix):
        self.frame.configure(bg=bg)
        self.label.configure(text=f"{prefix}  {text}", bg=bg, fg=fg)
        if not self.reserve_space and not self.frame.winfo_ismapped():
            self.frame.pack(fill="x", pady=(0, 8))

    def show_error(self, message):
        self._show(message, COLOR_SEMANTIC_RED_BG, COLOR_SEMANTIC_RED, "ERROR")

    def show_success(self, message):
        self._show(message, COLOR_SEMANTIC_GREEN_BG, COLOR_SEMANTIC_GREEN, "SUCCESS")

    def show_info(self, message):
        self._show(message, COLOR_INFO_BG, COLOR_CHARCOAL, "NOTE")

    def clear(self):
        self.label.configure(text="", bg=self.parent_bg, fg=self.parent_bg)
        self.frame.configure(bg=self.parent_bg)
        if not self.reserve_space:
            self.frame.pack_forget()


class ScrollFrame(tk.Frame):
    """A vertical scroll region that expands its child to the available width."""
    def __init__(self, parent, bg=COLOR_CANVAS):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner.bind("<Configure>", self._sync_scrollregion, add="+")
        self.canvas.bind("<Configure>", self._sync_width, add="+")
        self.canvas.bind("<Enter>", self._bind_mousewheel, add="+")
        self.canvas.bind("<Leave>", self._unbind_mousewheel, add="+")

    def _sync_scrollregion(self, _event=None):
        bbox = self.canvas.bbox("all")
        self.canvas.configure(scrollregion=bbox)
        if bbox and (bbox[3] - bbox[1]) > max(1, self.canvas.winfo_height()):
            if not self.scrollbar.winfo_ismapped():
                self.scrollbar.pack(side="right", fill="y")
        elif self.scrollbar.winfo_ismapped():
            self.scrollbar.pack_forget()

    def _sync_width(self, event):
        self.canvas.itemconfigure(self.window_id, width=event.width)

    def _bind_mousewheel(self, _event=None):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        if self.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def create_status_pill(parent, text, tone="success", bg=COLOR_SURFACE):
    tones = {
        "success": (COLOR_SEMANTIC_GREEN_BG, COLOR_SEMANTIC_GREEN),
        "warning": ("#F5EBDD", "#9C672A"),
        "danger": (COLOR_SEMANTIC_RED_BG, COLOR_SEMANTIC_RED),
        "neutral": (COLOR_SURFACE_ALT, COLOR_SLATE_MUTED),
        "accent": ("#E8F0D3", "#485F2E"),
    }
    fill, fg = tones.get(tone, tones["neutral"])
    wrap = tk.Frame(parent, bg=fill, padx=9, pady=4)
    make_label(wrap, text.upper(), size=7, color=fg, bg=fill, weight="bold").pack()
    return wrap


def draw_security_art(canvas: tk.Canvas):
    """Draw an original signal-lock illustration with responsive geometry."""
    canvas.delete("all")
    w = max(160, canvas.winfo_width())
    h = max(100, canvas.winfo_height())
    cx, cy = w * 0.68, h * 0.51
    max_r = min(w * 0.36, h * 0.47)
    # Subtle drafting grid
    for x in range(12, w, 28):
        canvas.create_line(x, 0, x, h, fill="#273229", width=1)
    for y in range(10, h, 28):
        canvas.create_line(0, y, w, y, fill="#273229", width=1)
    # Signal rings and broken tracking arcs
    for idx, scale in enumerate((1.0, 0.78, 0.55, 0.31)):
        r = max_r * scale
        canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#465447" if idx < 2 else "#68765E", width=1)
    canvas.create_arc(cx-max_r*1.12, cy-max_r*1.12, cx+max_r*1.12, cy+max_r*1.12,
                      start=205, extent=108, style="arc", outline=COLOR_ACCENT, width=3)
    # Keyhole / shield motif
    r = max(12, max_r * 0.17)
    canvas.create_oval(cx-r, cy-r*1.15, cx+r, cy+r*0.85, fill=COLOR_ACCENT, outline="")
    canvas.create_polygon(cx-r*0.58, cy+r*0.35, cx+r*0.58, cy+r*0.35,
                          cx+r*0.38, cy+r*1.35, cx-r*0.38, cy+r*1.35,
                          fill=COLOR_ACCENT, outline="")
    canvas.create_oval(cx-3, cy-2, cx+3, cy+4, fill=COLOR_DARK, outline="")
    # Orbit node and connector
    nx, ny = cx + max_r * 0.78, cy - max_r * 0.45
    canvas.create_line(cx, cy-max_r*0.1, nx, ny, fill=COLOR_ACCENT, dash=(3, 4), width=1)
    canvas.create_oval(nx-5, ny-5, nx+5, ny+5, fill=COLOR_ACCENT, outline=COLOR_ACCENT)
    canvas.create_text(18, h-18, text="NODE / 01", anchor="sw", fill="#AEB9A9",
                       font=("Consolas", 8, "normal"))


def build_auth_shell(parent, *, title, eyebrow, description, right_heading, right_subtitle):
    """Create a responsive 42/58 auth split and return its pane/form containers."""
    root = tk.Frame(parent, bg=COLOR_CANVAS)
    root.pack(fill="both", expand=True)
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=42, uniform="auth")
    root.grid_columnconfigure(1, weight=58, uniform="auth")

    left = tk.Frame(root, bg=COLOR_DARK)
    left.grid(row=0, column=0, sticky="nsew")
    right = tk.Frame(root, bg=COLOR_CANVAS)
    right.grid(row=0, column=1, sticky="nsew")

    brand = tk.Frame(left, bg=COLOR_DARK)
    brand.pack(fill="x", padx=28, pady=(26, 0))
    mark = tk.Frame(brand, bg=COLOR_ACCENT, width=34, height=34)
    mark.pack(side="left")
    mark.pack_propagate(False)
    make_label(mark, "K", size=19, color=COLOR_DARK, bg=COLOR_ACCENT, weight="bold", anchor="center").pack(expand=True)
    brand_words = tk.Frame(brand, bg=COLOR_DARK)
    brand_words.pack(side="left", padx=(10, 0))
    make_label(brand_words, "KEYSTONE", size=11, color="#F1F2E8", bg=COLOR_DARK, weight="bold").pack(anchor="w")
    make_label(brand_words, "LOCAL IDENTITY SYSTEM", size=7, color="#9CA797", bg=COLOR_DARK, weight="bold").pack(anchor="w", pady=(2, 0))

    hero = tk.Frame(left, bg=COLOR_DARK)
    hero.pack(fill="x", padx=28, pady=(38, 0))
    make_label(hero, eyebrow.upper(), size=8, color=COLOR_ACCENT, bg=COLOR_DARK, weight="bold").pack(anchor="w", pady=(0, 12))
    title_label = make_label(hero, title, size=30, color="#F1F2E8", bg=COLOR_DARK,
                             weight="bold", wraplength=420, justify="left")
    title_label.pack(anchor="w")
    description_label = make_label(hero, description, size=10, color="#AAB4A5", bg=COLOR_DARK,
                                   wraplength=380)
    description_label.pack(anchor="w", pady=(12, 0))

    art = tk.Canvas(left, bg=COLOR_DARK, height=170, highlightthickness=0, bd=0)
    art.pack(fill="x", padx=18, pady=(18, 2))
    art.bind("<Configure>", lambda _e: draw_security_art(art), add="+")

    left_bottom = tk.Frame(left, bg=COLOR_DARK)
    left_bottom.pack(side="bottom", fill="x", padx=28, pady=(8, 20))
    create_hairline(left_bottom, color=COLOR_DARK_LINE).pack(fill="x", pady=(0, 10))
    status_line = tk.Frame(left_bottom, bg=COLOR_DARK)
    status_line.pack(fill="x")
    tk.Canvas(status_line, width=8, height=8, bg=COLOR_DARK, highlightthickness=0).pack(side="left", padx=(0, 7), pady=3)
    status_dot = status_line.winfo_children()[0]
    status_dot.create_oval(1, 1, 7, 7, fill=COLOR_ACCENT, outline="")
    make_label(status_line, "LOCAL NODE  /  READY", size=7, color="#CBD5C7", bg=COLOR_DARK,
               weight="bold", family="Consolas").pack(side="left")
    make_label(left_bottom, "Your credentials stay on this device.", size=8, color="#7F8B7D",
               bg=COLOR_DARK).pack(anchor="w", pady=(5, 0))
    left._status_footer = left_bottom
    left._security_art = art

    def resize_left_copy(event):
        wrap = max(205, event.width - 56)
        compact = event.height < 650 or event.width < 370
        title_label.configure(
            wraplength=wrap,
            font=("Segoe UI", 25 if compact else 30, "bold"),
        )
        description_label.configure(wraplength=wrap)

        # On short/narrow windows, reclaim space for the complete sign-up
        # checklist while retaining the original illustration as a small motif.
        brand.pack_configure(pady=(16 if compact else 26, 0))
        hero.pack_configure(pady=(20 if compact else 38, 0))
        eyebrow_label = hero.winfo_children()[0]
        eyebrow_label.pack_configure(pady=(0, 8 if compact else 12))
        if compact:
            if description_label.winfo_manager():
                description_label.pack_forget()
            art.configure(height=56)
            art.pack_configure(pady=(8, 0))
        else:
            if not description_label.winfo_manager():
                description_label.pack(anchor="w", pady=(12, 0))
            art.configure(height=170)
            art.pack_configure(pady=(18, 2))

    left.bind("<Configure>", resize_left_copy, add="+")

    # Right-side form area; caller controls the form's contents.
    form_host = tk.Frame(right, bg=COLOR_CANVAS)
    form_host.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.84)
    make_label(form_host, right_heading.upper(), size=8, color=COLOR_FOCUS_RING,
               bg=COLOR_CANVAS, weight="bold").pack(anchor="w")
    title_lbl = make_label(form_host, right_subtitle, size=27, color=COLOR_INK,
                           bg=COLOR_CANVAS, weight="bold")
    title_lbl.pack(anchor="w", pady=(6, 5))

    def position_form(event=None):
        if event is None:
            height = right.winfo_height()
        else:
            height = event.height
        requested = form_host.winfo_reqheight()
        if height > requested + 54:
            form_host.place_configure(rely=0.5, y=0, anchor="center")
        else:
            form_host.place_configure(rely=0, y=18, anchor="n")
        available = max(280, right.winfo_width() - 56)
        form_host.place_configure(width=min(510, available), relwidth=0)

    right.bind("<Configure>", position_form, add="+")
    form_host.bind("<Configure>", lambda _e: position_form(), add="+")
    return root, left, right, form_host


def build_workspace_shell(parent, app, *, active, username):
    """Build workspace navigation and a scrollable content region."""
    root = tk.Frame(parent, bg=COLOR_CANVAS)
    root.pack(fill="both", expand=True)
    sidebar = tk.Frame(root, bg=COLOR_DARK, width=204)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=COLOR_DARK)
    brand.pack(fill="x", padx=18, pady=(22, 24))
    mark = tk.Frame(brand, bg=COLOR_ACCENT, width=30, height=30)
    mark.pack(side="left")
    mark.pack_propagate(False)
    make_label(mark, "K", size=17, color=COLOR_DARK, bg=COLOR_ACCENT, weight="bold", anchor="center").pack(expand=True)
    brand_text = tk.Frame(brand, bg=COLOR_DARK)
    brand_text.pack(side="left", padx=(9, 0))
    make_label(brand_text, "KEYSTONE", size=10, color="#F1F2E8", bg=COLOR_DARK, weight="bold").pack(anchor="w")
    make_label(brand_text, "IDENTITY / LOCAL", size=7, color="#9CA797", bg=COLOR_DARK, weight="bold").pack(anchor="w", pady=(2, 0))

    make_label(sidebar, "WORKSPACE", size=7, color="#7E8A7D", bg=COLOR_DARK, weight="bold").pack(anchor="w", padx=20, pady=(0, 9))
    nav_area = tk.Frame(sidebar, bg=COLOR_DARK)
    nav_area.pack(fill="x", padx=10)
    nav_specs = [
        ("01", "Overview", "overview", lambda: _show_screen(app, "dashboard")),
        ("02", "Activity log", "activity", lambda: _show_screen(app, "activity")),
        ("03", "Preferences", "settings", lambda: _show_screen(app, "settings")),
    ]
    for code, label, key, callback in nav_specs:
        selected = key == active
        row = tk.Frame(nav_area, bg=COLOR_DARK_RAISED if selected else COLOR_DARK,
                       highlightthickness=0, bd=0)
        row.pack(fill="x", pady=3)
        indicator = tk.Frame(row, bg=COLOR_ACCENT if selected else COLOR_DARK,
                             width=3)
        indicator.pack(side="left", fill="y")
        btn = tk.Button(row, text=f"{code}    {label}", command=callback,
                        font=("Segoe UI", 9, "bold" if selected else "normal"),
                        bg=COLOR_DARK_RAISED if selected else COLOR_DARK,
                        fg=COLOR_ACCENT if selected else "#BAC3B6",
                        activebackground=COLOR_DARK_RAISED,
                        activeforeground=COLOR_ACCENT, relief="flat", bd=0, borderwidth=0,
                        highlightthickness=0, highlightbackground=COLOR_DARK,
                        highlightcolor=COLOR_DARK, anchor="w", padx=13, pady=12,
                        cursor="hand2", takefocus=True)
        btn.pack(side="left", fill="x", expand=True)

    bottom = tk.Frame(sidebar, bg=COLOR_DARK)
    bottom.pack(side="bottom", fill="x", padx=16, pady=18)
    create_hairline(bottom, color=COLOR_DARK_LINE).pack(fill="x", pady=(0, 12))
    pill = tk.Frame(bottom, bg="#283528", padx=9, pady=7)
    pill.pack(fill="x")
    make_label(pill, "●  NODE ONLINE", size=7, color=COLOR_ACCENT,
               bg="#283528", weight="bold", family="Consolas").pack(anchor="w")
    make_label(bottom, f"SIGNED IN  /  {username}", size=7, color="#9CA797",
               bg=COLOR_DARK, weight="bold").pack(anchor="w", pady=(10, 0))

    main = tk.Frame(root, bg=COLOR_CANVAS)
    main.pack(side="left", fill="both", expand=True)
    topbar = tk.Frame(main, bg=COLOR_SURFACE, height=55)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    make_label(topbar, "KEYSTONE     /     ACCOUNT CONSOLE", size=8,
               color=COLOR_SLATE_MUTED, bg=COLOR_SURFACE,
               weight="bold", family="Consolas").pack(side="left", padx=22)
    signout = make_button(topbar, "Sign out  ↗", lambda: _logout(app),
                          variant="secondary", padx=12, pady=6,
                          font=("Segoe UI", 8, "bold"))
    signout.pack(side="right", padx=16, pady=9)
    create_hairline(main, color=COLOR_HAIRLINE).pack(fill="x")
    scroll = ScrollFrame(main, bg=COLOR_CANVAS)
    scroll.pack(fill="both", expand=True)
    content = tk.Frame(scroll.inner, bg=COLOR_CANVAS)
    content.pack(fill="x", padx=24, pady=22)
    scroll.inner.bind("<Configure>", lambda e: _set_content_padding(content, e.width), add="+")
    return root, sidebar, main, content


def _set_content_padding(content, width):
    # Content gutters scale with the available desktop viewport.
    pad = 26 if width > 900 else 16
    content.pack_configure(padx=pad, pady=20)


def _show_screen(app, target):
    if target == "dashboard":
        from ui.screens.dashboard import DashboardScreen
        app.show_screen(DashboardScreen)
    elif target == "activity":
        from ui.screens.activity import ActivityScreen
        app.show_screen(ActivityScreen)
    elif target == "settings":
        from ui.screens.settings import SettingsScreen
        app.show_screen(SettingsScreen)


def _logout(app):
    app.clear_session()
    from ui.screens.login import LoginScreen
    app.show_screen(LoginScreen)


def create_page_header(parent, eyebrow, title, subtitle):
    block = tk.Frame(parent, bg=COLOR_CANVAS)
    block.pack(fill="x", pady=(0, 18))
    make_label(block, eyebrow.upper(), size=8, color=COLOR_FOCUS_RING,
               bg=COLOR_CANVAS, weight="bold").pack(anchor="w")
    title_label = make_label(block, title, size=25, color=COLOR_INK,
                             bg=COLOR_CANVAS, weight="bold")
    title_label.pack(anchor="w", pady=(5, 4))
    subtitle_label = make_label(block, subtitle, size=9, color=COLOR_SLATE_MUTED,
                                bg=COLOR_CANVAS, wraplength=760)
    subtitle_label.pack(anchor="w")

    def adapt_header(event):
        # Prevent long page titles and subtitles from being cut off in compact windows.
        title_label.configure(
            wraplength=max(260, event.width - 4),
            font=("Segoe UI", 22 if event.width < 570 else 25, "bold"),
        )
        subtitle_label.configure(wraplength=max(220, event.width - 4))

    block.bind("<Configure>", adapt_header, add="+")
    return block


def create_section_header(parent, eyebrow, title, *, bg=COLOR_SURFACE):
    block = tk.Frame(parent, bg=bg)
    make_label(block, eyebrow.upper(), size=7, color=COLOR_FOCUS_RING,
               bg=bg, weight="bold").pack(anchor="w")
    make_label(block, title, size=14, color=COLOR_INK,
               bg=bg, weight="bold").pack(anchor="w", pady=(4, 8))
    return block


def create_key_value_row(parent, key, value, *, status_color=None, has_status_dot=False,
                         is_last=False, bg=COLOR_SURFACE):
    row = tk.Frame(parent, bg=bg)
    row.pack(fill="x", pady=(7, 7))
    make_label(row, key.upper(), size=7, color=COLOR_SLATE_MUTED,
               bg=bg, weight="bold").pack(anchor="w")
    value_row = tk.Frame(row, bg=bg)
    value_row.pack(fill="x", pady=(3, 0))
    if has_status_dot:
        dot = tk.Canvas(value_row, width=8, height=8, bg=bg, highlightthickness=0)
        dot.pack(side="left", padx=(0, 7), pady=3)
        dot.create_oval(1, 1, 7, 7, fill=status_color or COLOR_SEMANTIC_GREEN, outline="")
    make_label(value_row, str(value), size=9,
               color=status_color or COLOR_INK, bg=bg, weight="bold").pack(side="left")
    if not is_last:
        create_hairline(parent, color=COLOR_HAIRLINE).pack(fill="x", pady=(0, 0))
    return row


def create_metric_tile(parent, label, value, detail, *, accent=False):
    outer, inner = create_card(parent, padding=14, accent=accent)
    make_label(inner, label.upper(), size=7, color=COLOR_SLATE_MUTED,
               bg=COLOR_SURFACE, weight="bold").pack(anchor="w")
    value_label = make_label(inner, value, size=21, color=COLOR_INK,
                             bg=COLOR_SURFACE, weight="bold")
    value_label.pack(anchor="w", pady=(7, 2))
    detail_label = make_label(inner, detail, size=8, color=COLOR_SLATE_MUTED,
                              bg=COLOR_SURFACE, wraplength=220)
    detail_label.pack(anchor="w")

    def adapt_tile(event):
        # Tile captions wrap to their actual card width; values step down slightly
        # on narrow cards instead of being clipped by the neighbouring tile.
        text_width = max(92, event.width - 34)
        detail_label.configure(wraplength=text_width)
        value_label.configure(
            wraplength=text_width,
            font=("Segoe UI", 17 if event.width < 190 else 21, "bold"),
        )

    outer.bind("<Configure>", adapt_tile, add="+")
    outer.value_label = value_label
    outer.detail_label = detail_label
    return outer
