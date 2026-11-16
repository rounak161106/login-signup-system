"""
Main Application Class and Window Router.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Provides:
- Subclassed tk.Tk main application window.
- Centered startup geometry (840x580) with minimum size enforcement (720x500).
- Fully responsive layout and resizability.
- Central container and clean screen navigation router (show_screen).
- Session state dictionary.
"""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, Optional, Type
from config import (
    APP_TITLE,
    WINDOW_INITIAL_HEIGHT,
    WINDOW_INITIAL_WIDTH,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
)
from ui.theme import setup_theme


class App(tk.Tk):
    """Main desktop application window and navigation controller."""

    def __init__(self):
        super().__init__()

        # 1. Window Configuration
        self.title(APP_TITLE)
        self.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resizable(True, True)

        # Center window on screen
        self._center_window(WINDOW_INITIAL_WIDTH, WINDOW_INITIAL_HEIGHT)

        # 2. Configure Theme and Styles
        self.style = setup_theme(self)

        # 3. Active User Session State
        self.session: Dict[str, Any] = {
            "user_id": None,
            "username": None,
            "previous_login_at": None,
            "session_started_at": None,
        }

        # 4. Main Container Frame (expands to fill window)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.container = ttk.Frame(self, style="TFrame")
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # 5. Screen Navigation State
        self.current_screen: Optional[ttk.Frame] = None

        # Start on Login screen by default
        from ui.screens.login import LoginScreen
        self.show_screen(LoginScreen)

    def _center_window(self, width: int, height: int) -> None:
        """Centers the Tkinter window on the primary monitor."""
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def show_screen(self, screen_class: Type[ttk.Frame], **kwargs) -> ttk.Frame:
        """
        Transitions to a new screen cleanly:
        1. Destroys the existing active screen frame, freeing widgets and memory.
        2. Instantiates the new screen class inside the master container.
        3. Configures grid placement with sticky='nsew' to expand responsively.
        4. Updates self.current_screen reference.
        """
        if self.current_screen is not None:
            self.current_screen.destroy()

        self.current_screen = screen_class(self.container, self, **kwargs)
        self.current_screen.grid(row=0, column=0, sticky="nsew")
        return self.current_screen
