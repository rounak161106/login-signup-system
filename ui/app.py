"""
Main Application Class and Window Router.
Login and Signup System.

Provides:
- Subclassed tk.Tk main application window.
- Centered startup geometry (840x580) with minimum size enforcement (720x500).
- Fully responsive layout and resizability.
- Central container and clean screen navigation router (show_screen).
- Session state dictionary.
"""

import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, Optional, Type, Union
from pathlib import Path
import config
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

    def __init__(self, db_path: Optional[Union[str, Path]] = None):
        super().__init__()
        self._db_path = Path(db_path) if db_path else None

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
            "created_at": None,
            "previous_login_at": None,
            "is_active": None,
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

    @property
    def db_path(self) -> Path:
        """Returns explicitly injected db_path or dynamically resolves config.DB_PATH."""
        return self._db_path if self._db_path is not None else config.DB_PATH

    @db_path.setter
    def db_path(self, value: Optional[Union[str, Path]]) -> None:
        self._db_path = Path(value) if value is not None else None

    def _center_window(self, width: int, height: int) -> None:
        """Centers the Tkinter window on the primary monitor."""
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def is_authenticated(self) -> bool:
        """Returns True if a valid user session is established."""
        return bool(self.session and self.session.get("user_id"))

    def clear_session(self) -> None:
        """Wipes in-memory session data cleanly on logout."""
        self.session = {
            "user_id": None,
            "username": None,
            "created_at": None,
            "previous_login_at": None,
            "is_active": None,
            "session_started_at": None,
        }

    def show_screen(self, screen_class: Type[ttk.Frame], **kwargs) -> ttk.Frame:
        """
        Transitions to a new screen cleanly:
        1. Checks central authentication guard for protected screens.
        2. Destroys the existing active screen frame, freeing widgets and memory.
        3. Instantiates the new screen class inside the master container.
        4. Configures grid placement with sticky='nsew' to expand responsively.
        5. Updates self.current_screen reference.
        """
        # Central Authentication Guard: Redirect unauthenticated access to Login
        PROTECTED_SCREEN_NAMES = {"DashboardScreen", "ActivityScreen", "SettingsScreen"}
        if screen_class.__name__ in PROTECTED_SCREEN_NAMES and not self.is_authenticated():
            from ui.screens.login import LoginScreen
            return self.show_screen(LoginScreen)

        if self.current_screen is not None:
            self.current_screen.destroy()

        self.current_screen = screen_class(self.container, self, **kwargs)
        self.current_screen.grid(row=0, column=0, sticky="nsew")
        return self.current_screen
