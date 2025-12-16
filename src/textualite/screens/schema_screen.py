"""Schema screen for displaying database schema and relationships."""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Header, Footer, Button, Static

from textualite.database.connection import DatabaseConnection
from textualite.database.schema import SchemaInspector
from textualite.widgets.schema_viewer import SchemaViewerWidget
from textualite.widgets.dialogs import ErrorDialog
from textual import on


class SchemaScreen(Screen):
    """Screen for displaying database schema and table relationships."""

    DEFAULT_CSS = """
    SchemaScreen {
        layout: vertical;
    }

    #schema-header {
        dock: top;
        height: 3;
        background: $primary;
        padding: 0 2;
    }

    #schema-title {
        width: 1fr;
        content-align: left middle;
        text-style: bold;
    }

    #schema-actions {
        width: auto;
        height: 3;
        align: right middle;
    }

    #schema-actions Button {
        margin: 0 1;
    }

    #schema-content {
        width: 100%;
        height: 1fr;
    }
    """

    def __init__(
        self,
        connection: DatabaseConnection,
        table_name: str | None = None,
        **kwargs
    ) -> None:
        """Initialize schema screen.

        Args:
            connection: Active database connection
            table_name: Optional table name to display schema for
        """
        super().__init__(**kwargs)
        self.connection = connection
        self.table_name = table_name
        self.schema_inspector = SchemaInspector(connection)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header()

        with Horizontal(id="schema-header"):
            title = f"Schema: {self.table_name}" if self.table_name else "Database Schema"
            yield Static(title, id="schema-title")
            with Horizontal(id="schema-actions"):
                yield Button("All Tables", id="show-all-tables", variant="primary")
                yield Button("Close", id="close-schema", variant="default")

        with Vertical(id="schema-content"):
            yield SchemaViewerWidget(id="schema-viewer")

        yield Footer()

    def on_mount(self) -> None:
        """Handle screen mount event."""
        if self.table_name:
            self._show_table_schema(self.table_name)
        else:
            self._show_all_schemas()

    def _show_table_schema(self, table_name: str) -> None:
        """Show schema for a specific table.

        Args:
            table_name: Name of the table
        """
        try:
            table_info = self.schema_inspector.get_table_info(table_name)
            schema_viewer = self.query_one("#schema-viewer", SchemaViewerWidget)
            schema_viewer.display_table_schema(table_info)

            # Update header
            title = self.query_one("#schema-title", Static)
            title.update(f"Schema: {table_name}")

        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Failed to Load Schema"))

    def _show_all_schemas(self) -> None:
        """Show all table schemas and relationships."""
        try:
            table_names = self.schema_inspector.get_all_tables()
            tables = [self.schema_inspector.get_table_info(name) for name in table_names]

            schema_viewer = self.query_one("#schema-viewer", SchemaViewerWidget)
            schema_viewer.display_database_relationships(tables)

            # Update header
            title = self.query_one("#schema-title", Static)
            title.update("Database Schema")

        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Failed to Load Schema"))

    @on(Button.Pressed, "#show-all-tables")
    def on_show_all_tables(self) -> None:
        """Handle show all tables button."""
        self.table_name = None
        self._show_all_schemas()

    @on(Button.Pressed, "#close-schema")
    def on_close_schema(self) -> None:
        """Handle close button."""
        self.app.pop_screen()
