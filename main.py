"""
Main Application Entry Point.
Course: CSM 216 - Python Project
Student: Rounak Prasad

Initializes the SQLite database and launches the Tkinter desktop GUI.
"""

import sys
from config import DB_PATH
from database import init_database
from ui.app import App


def main() -> None:
    """Initializes database schema and starts the desktop application mainloop."""
    # Ensure database schema is initialized safely and idempotently
    init_database(DB_PATH)

    # Instantiate and run main application window
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
