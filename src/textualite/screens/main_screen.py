"""Main application screen with 3-panel layout."""

from pathlib import Path
from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, Container
from textual.reactive import reactive
from textual.screen import Screen
from textual.widgets import Header, Footer

from textualite.database.connection import DatabaseConnection
from textualite.database.schema import SchemaInspector
from textualite.database.query_executor import QueryExecutor
from textualite.database.exporter import DataExporter
from textualite.widgets.table_list import TableListWidget, TableSelected
from textualite.widgets.query_editor import QueryEditorWidget, QueryExecuted
from textualite.widgets.results_view import ResultsViewWidget, PageChanged, PageSizeChanged
from textualite.widgets.dialogs import ExportDialog, ErrorDialog
from textualite.models.database import TableInfo
from textualite.config import MSG_NO_DATABASE


class MainScreen(Screen):
    """Main application screen with query interface."""

    BINDINGS = [
        Binding("tab", "focus_next_panel", "Next Panel", priority=True),
        Binding("shift+tab", "focus_previous_panel", "Previous Panel", priority=True),
        Binding("alt+1", "focus_panel_1", "Sidebar", show=False),
        Binding("alt+2", "focus_panel_2", "Query Editor", show=False),
        Binding("alt+3", "focus_panel_3", "Results", show=False),
    ]

    PANELS = [
        {"id": "table-list", "name": "Sidebar"},
        {"id": "query-editor", "name": "Query Editor"},
        {"id": "results-view", "name": "Results"},
    ]

    current_panel_index: reactive[int] = reactive(0)

    DEFAULT_CSS = """
    MainScreen {
        layout: horizontal;
    }

    #sidebar {
        width: 25%;
        height: 100%;
        border-right: solid $primary;
    }

    #main-content {
        width: 75%;
        height: 100%;
        layout: vertical;
    }

    #query-editor-container {
        height: 40%;
        border-bottom: solid $primary;
    }

    #results-container {
        height: 60%;
    }
    """

    def __init__(
        self,
        connection: DatabaseConnection | None = None,
        **kwargs
    ) -> None:
        """Initialize main screen.

        Args:
            connection: Active database connection
        """
        super().__init__(**kwargs)
        self.connection = connection
        self.schema_inspector: SchemaInspector | None = None
        self.query_executor: QueryExecutor | None = None
        self.current_query: str = ""

        if connection and connection.is_open:
            self.schema_inspector = SchemaInspector(connection)
            self.query_executor = QueryExecutor(connection)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header()

        with Horizontal():
            # Sidebar with table list
            with Container(id="sidebar"):
                yield TableListWidget(id="table-list")

            # Main content area
            with Vertical(id="main-content"):
                # Query editor
                with Container(id="query-editor-container"):
                    yield QueryEditorWidget(id="query-editor")

                # Results view
                with Container(id="results-container"):
                    yield ResultsViewWidget(id="results-view")

        yield Footer()

    def on_mount(self) -> None:
        """Handle screen mount event."""
        if self.connection and self.schema_inspector:
            self._load_tables()
        else:
            self.query_one("#results-view", ResultsViewWidget).show_message(MSG_NO_DATABASE)

    def set_connection(self, connection: DatabaseConnection) -> None:
        """Set the database connection.

        Args:
            connection: New database connection
        """
        self.connection = connection
        self.schema_inspector = SchemaInspector(connection)
        self.query_executor = QueryExecutor(connection)
        self._load_tables()

    def _load_tables(self) -> None:
        """Load tables from database."""
        if not self.schema_inspector:
            return

        try:
            table_names = self.schema_inspector.get_all_tables()
            tables = [self.schema_inspector.get_table_info(name) for name in table_names]

            table_list = self.query_one("#table-list", TableListWidget)
            table_list.set_tables(tables)

            self.app.notify(f"Loaded {len(tables)} tables", timeout=3)
        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Failed to Load Tables"))

    @on(TableSelected)
    def on_table_selected(self, event: TableSelected) -> None:
        """Handle table selection.

        Args:
            event: Table selected event
        """
        if not self.query_executor:
            return

        try:
            # Generate and execute SELECT query
            query = f"SELECT * FROM [{event.table_name}]"

            # Update query editor
            query_editor = self.query_one("#query-editor", QueryEditorWidget)
            query_editor.set_query(query)

            # Execute query
            self._execute_query(query, page=1)

        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Query Error"))

    @on(QueryExecuted)
    def on_query_executed(self, event: QueryExecuted) -> None:
        """Handle query execution request.

        Args:
            event: Query executed event
        """
        self._execute_query(event.query, page=1)

    def _execute_query(self, query: str, page: int = 1) -> None:
        """Execute a SQL query.

        Args:
            query: SQL query to execute
            page: Page number for pagination
        """
        if not self.query_executor:
            self.app.notify("No database open", severity="error", timeout=3)
            return

        self.current_query = query
        results_view = self.query_one("#results-view", ResultsViewWidget)

        try:
            # Execute query with pagination
            result = self.query_executor.execute(
                query,
                page_number=page,
                page_size=results_view.page_size,
            )

            if result.success:
                # Display results
                results_view.display_results(result, page)

                # Show notification
                if result.is_select:
                    exec_time = result.format_execution_time() if hasattr(result, 'format_execution_time') else f"{result.execution_time:.2f}s"
                    self.app.notify(
                        f"Query executed in {exec_time} - {result.row_count} rows",
                        timeout=3
                    )
                else:
                    self.app.notify(
                        f"Query executed - {result.affected_rows} rows affected",
                        timeout=3
                    )

                    # Reload tables if schema might have changed
                    if any(keyword in query.upper() for keyword in ["CREATE", "DROP", "ALTER"]):
                        self._load_tables()
            else:
                # Show error
                self.app.push_screen(ErrorDialog(result.error_message or "Unknown error", "Query Error"))

        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Query Execution Failed"))

    @on(PageChanged)
    def on_page_changed(self, event: PageChanged) -> None:
        """Handle page change event.

        Args:
            event: Page changed event
        """
        if self.current_query:
            self._execute_query(self.current_query, page=event.page_number)

    @on(PageSizeChanged)
    def on_page_size_changed(self, event: PageSizeChanged) -> None:
        """Handle page size change event.

        Args:
            event: Page size changed event
        """
        if self.current_query:
            self._execute_query(self.current_query, page=1)

    async def action_export_results(self) -> None:
        """Export current results."""
        results_view = self.query_one("#results-view", ResultsViewWidget)
        result = results_view.get_current_result()

        if not result or not result.success or not result.rows:
            self.app.notify("No results to export", severity="warning", timeout=3)
            return

        # Get suggested filename
        suggested_filename = DataExporter.get_suggested_filename(
            self.current_query,
            "csv"
        )

        # Show export dialog
        export_result = await self.app.push_screen_wait(
            ExportDialog(suggested_filename)
        )

        if export_result:
            format_type, filename = export_result
            self._export_data(result, filename, format_type)

    def _export_data(self, result, filename: str, format_type: str) -> None:
        """Export data to file.

        Args:
            result: QueryResult to export
            filename: Output filename
            format_type: Export format ('csv' or 'json')
        """
        # Add extension if missing
        if not filename.endswith(f".{format_type}"):
            filename += f".{format_type}"

        output_path = Path.cwd() / filename

        try:
            if format_type == "csv":
                success, error = DataExporter.export_to_csv(result, output_path)
            elif format_type == "json":
                success, error = DataExporter.export_to_json(result, output_path)
            else:
                self.app.notify(f"Unsupported format: {format_type}", severity="error")
                return

            if success:
                self.app.notify(f"Exported to {output_path}", timeout=5)
            else:
                self.app.push_screen(ErrorDialog(error or "Unknown error", "Export Failed"))

        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Export Failed"))

    def refresh_tables(self) -> None:
        """Refresh the table list."""
        self._load_tables()

    def _focus_panel(self, index: int) -> None:
        """Focus a specific panel by index.

        Args:
            index: Panel index (0-2)
        """
        if 0 <= index < len(self.PANELS):
            self.current_panel_index = index
            panel_config = self.PANELS[index]
            panel_id = panel_config["id"]

            try:
                widget = self.query_one(f"#{panel_id}")

                # Call panel-specific focus method
                if panel_id == "table-list":
                    if hasattr(widget, 'focus_panel'):
                        widget.focus_panel()
                    else:
                        widget.focus()
                elif panel_id == "query-editor":
                    if hasattr(widget, 'focus_editor'):
                        widget.focus_editor()
                    else:
                        widget.focus()
                elif panel_id == "results-view":
                    if hasattr(widget, 'focus_panel'):
                        widget.focus_panel()
                    else:
                        widget.focus()

            except Exception as e:
                # Panel widget not found or not focusable
                self.app.log.warning(f"Could not focus panel {panel_id}: {e}")

    def action_focus_next_panel(self) -> None:
        """Focus the next panel in sequence."""
        next_index = (self.current_panel_index + 1) % len(self.PANELS)
        self._focus_panel(next_index)

    def action_focus_previous_panel(self) -> None:
        """Focus the previous panel in sequence."""
        prev_index = (self.current_panel_index - 1) % len(self.PANELS)
        self._focus_panel(prev_index)

    def action_focus_panel_1(self) -> None:
        """Focus sidebar panel."""
        self._focus_panel(0)

    def action_focus_panel_2(self) -> None:
        """Focus query editor panel."""
        self._focus_panel(1)

    def action_focus_panel_3(self) -> None:
        """Focus results panel."""
        self._focus_panel(2)
