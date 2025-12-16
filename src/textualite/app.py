"""Main Textualite application class."""

from pathlib import Path
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive

from textualite.database.connection import DatabaseConnection
from textualite.screens.main_screen import MainScreen
from textualite.screens.schema_screen import SchemaScreen
from textualite.widgets.file_picker import FilePickerDialog
from textualite.widgets.dialogs import ErrorDialog
from textualite.config import APP_NAME, APP_VERSION, THEME_DARK, THEME_LIGHT
from textualite.settings import Settings


class TextualiteSQLiteApp(App):
    """A full-featured SQLite client for the terminal."""

    CSS_PATH = "themes/custom.tcss"

    BINDINGS = [
        Binding("alt+o", "open_database", "Open Database", priority=True),
        Binding("alt+c", "close_database", "Close Database"),
        Binding("alt+t", "toggle_dark", "Toggle Theme"),
        Binding("alt+e", "export_results", "Export Results"),
        Binding("alt+s", "show_schema", "Show Schema"),
        Binding("alt+q", "quit", "Quit", priority=True),
        Binding("f1", "show_help", "Help"),
    ]

    TITLE = APP_NAME
    SUB_TITLE = f"v{APP_VERSION}"

    current_database: reactive[Path | None] = reactive(None)
    connection: DatabaseConnection | None = None

    def __init__(self, database_path: Path | str | None = None, theme: str | None = None, **kwargs) -> None:
        """Initialize the application.

        Args:
            database_path: Optional path to database file to open on startup
            theme: Optional theme to use (overrides saved preference)
        """
        super().__init__(**kwargs)
        self.initial_database = Path(database_path) if database_path else None
        self.settings = Settings()

        # Set theme: CLI argument > saved preference > default
        if theme:
            self.theme = theme
            self.settings.set_theme(theme)
        else:
            self.theme = self.settings.get_theme()

    def on_mount(self) -> None:
        """Handle application mount event."""
        # Install main screen
        self.push_screen(MainScreen(self.connection))

        # Open initial database if provided
        if self.initial_database and self.initial_database.exists():
            self._open_database(self.initial_database)

    def watch_theme(self, theme: str) -> None:
        """Watch for theme changes and save preference.

        Args:
            theme: New theme name
        """
        # Save theme preference whenever it changes
        # This catches changes from command palette, action_toggle_dark, etc.
        if hasattr(self, 'settings'):
            self.settings.set_theme(theme)

    async def action_open_database(self) -> None:
        """Open database file picker."""
        start_path = self.current_database.parent if self.current_database else Path.cwd()
        result = await self.push_screen_wait(FilePickerDialog(start_path))

        if result:
            # Validate file has correct extension
            from textualite.config import DB_EXTENSIONS
            if result.suffix.lower() not in DB_EXTENSIONS:
                self.notify(
                    f"Invalid file type. Expected {', '.join(DB_EXTENSIONS)}",
                    severity="error",
                    timeout=5,
                )
                return

            self._open_database(result)

    def _open_database(self, db_path: Path) -> None:
        """Open a database file.

        Args:
            db_path: Path to database file
        """
        # Close existing connection
        if self.connection:
            self.connection.close()

        try:
            # Open new connection
            self.connection = DatabaseConnection(db_path)
            self.connection.connect()
            self.current_database = db_path

            # Update sub-title with database name
            self.sub_title = f"v{APP_VERSION} - {db_path.name}"

            # Update main screen
            if isinstance(self.screen, MainScreen):
                self.screen.set_connection(self.connection)

            self.notify(f"Opened database: {db_path.name}", timeout=3)

        except Exception as e:
            self.push_screen(ErrorDialog(str(e), "Failed to Open Database"))

    def action_close_database(self) -> None:
        """Close the current database."""
        if self.connection:
            self.connection.close()
            self.connection = None
            self.current_database = None
            self.sub_title = f"v{APP_VERSION}"
            self.notify("Database closed", timeout=3)

            # Reset main screen
            if isinstance(self.screen, MainScreen):
                self.push_screen(MainScreen(None))
        else:
            self.notify("No database open", severity="warning", timeout=3)

    def action_toggle_dark(self) -> None:
        """Toggle dark/light theme."""
        self.theme = THEME_LIGHT if self.theme == THEME_DARK else THEME_DARK
        theme_name = "Light" if self.theme == THEME_LIGHT else "Dark"
        self.notify(f"Switched to {theme_name} theme", timeout=2)

    def action_export_results(self) -> None:
        """Export current query results."""
        if isinstance(self.screen, MainScreen):
            self.screen.action_export_results()
        else:
            self.notify("Export is only available on the main screen", severity="warning", timeout=3)

    def action_show_schema(self) -> None:
        """Show database schema."""
        if not self.connection or not self.connection.is_open:
            self.notify("No database open", severity="warning", timeout=3)
            return

        self.push_screen(SchemaScreen(self.connection))

    def action_show_help(self) -> None:
        """Show help screen."""
        from textualite.config import KEYBOARD_SHORTCUTS

        help_text = "[bold cyan]Keyboard Shortcuts:[/bold cyan]\n\n"
        for key, description in KEYBOARD_SHORTCUTS.items():
            help_text += f"[yellow]{key:15}[/yellow] {description}\n"

        self.push_screen(ErrorDialog(help_text, "Help"))

    def action_quit(self) -> None:
        """Quit the application."""
        # Close database connection
        if self.connection:
            self.connection.close()

        self.exit()

    def on_unmount(self) -> None:
        """Handle application unmount event."""
        # Ensure database connection is closed
        if self.connection:
            self.connection.close()
