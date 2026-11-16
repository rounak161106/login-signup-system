"""
Main Application Entry Point.
Login and Signup System.

Initializes the SQLite database and launches the Tkinter desktop GUI.
"""

import sys
from config import DB_PATH
from database import init_database
from ui.app import App


def _enable_high_dpi() -> None:
    """Enables system DPI awareness on Windows for crisp font and hairline rendering."""
    if sys.platform == "win32":
        try:
            import ctypes
            # PROCESS_SYSTEM_DPI_AWARE = 1
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def main() -> None:
    """Initializes database schema and starts the desktop application mainloop."""
    _enable_high_dpi()
    init_database(DB_PATH)
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
