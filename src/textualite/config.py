"""Configuration constants and presets for Textualite."""

from pathlib import Path
from typing import Final

# Application metadata
APP_NAME: Final[str] = "Textualite"
APP_VERSION: Final[str] = "0.1.0"
APP_DESCRIPTION: Final[str] = "A full-featured SQLite client for the terminal"

# File paths
HOME_DIR: Final[Path] = Path.home()
CONFIG_DIR: Final[Path] = HOME_DIR / ".textualite"
HISTORY_DB_PATH: Final[Path] = CONFIG_DIR / "history.db"

# Database file extensions
DB_EXTENSIONS: Final[tuple[str, ...]] = (".db", ".sqlite", ".sqlite3")

# Pagination presets (rows per page)
PAGE_SIZE_PRESETS: Final[list[int]] = [10, 25, 50, 100, 500, 1000]
DEFAULT_PAGE_SIZE: Final[int] = 50

# Query execution
QUERY_TIMEOUT: Final[int] = 30  # seconds
MAX_DISPLAY_ROWS: Final[int] = 10000  # Maximum rows to load into DataTable

# UI Layout
SIDEBAR_WIDTH: Final[int] = 20  # percentage
QUERY_EDITOR_HEIGHT: Final[int] = 40  # percentage
RESULTS_VIEW_HEIGHT: Final[int] = 60  # percentage

# Themes
THEME_DARK: Final[str] = "textual-dark"
THEME_LIGHT: Final[str] = "textual-light"

# Export formats
EXPORT_FORMATS: Final[list[str]] = ["CSV", "JSON"]

# SQL Keywords (for syntax highlighting and validation)
SQL_KEYWORDS: Final[tuple[str, ...]] = (
    "SELECT", "FROM", "WHERE", "INSERT", "UPDATE", "DELETE",
    "CREATE", "ALTER", "DROP", "TABLE", "INDEX", "VIEW",
    "JOIN", "INNER", "LEFT", "RIGHT", "OUTER", "ON",
    "GROUP", "BY", "ORDER", "HAVING", "LIMIT", "OFFSET",
    "AS", "DISTINCT", "NULL", "NOT", "AND", "OR", "IN",
    "LIKE", "BETWEEN", "EXISTS", "CASE", "WHEN", "THEN",
    "ELSE", "END", "UNION", "INTERSECT", "EXCEPT",
)

# Destructive SQL operations (require confirmation)
DESTRUCTIVE_KEYWORDS: Final[tuple[str, ...]] = (
    "DROP", "DELETE", "TRUNCATE", "ALTER"
)

# Default column widths for common SQLite types
COLUMN_WIDTHS: Final[dict[str, int]] = {
    "INTEGER": 12,
    "REAL": 15,
    "TEXT": 30,
    "BLOB": 20,
    "NULL": 10,
}

# Messages
MSG_NO_DATABASE: Final[str] = "No database open. Press Ctrl+O to open a database."
MSG_NO_RESULTS: Final[str] = "No results to display."
MSG_QUERY_SUCCESS: Final[str] = "Query executed successfully"
MSG_QUERY_ERROR: Final[str] = "Query execution failed"
MSG_EXPORT_SUCCESS: Final[str] = "Data exported successfully"
MSG_EXPORT_ERROR: Final[str] = "Export failed"

# Help text
KEYBOARD_SHORTCUTS: Final[dict[str, str]] = {
    "Alt+O": "Open database file",
    "Alt+C": "Close database",
    "Alt+T": "Toggle dark/light theme",
    "Alt+E": "Export results",
    "Alt+S": "Show schema",
    "Alt+H": "Show query history",
    "Alt+Q": "Quit application",
    "F1": "Show help",
    "Ctrl+Enter": "Execute query",
    "Tab": "Next panel",
    "Shift+Tab": "Previous panel",
    "Alt+1": "Focus sidebar",
    "Alt+2": "Focus query editor",
    "Alt+3": "Focus results",
    "Escape": "Cancel/Close dialog",
}
