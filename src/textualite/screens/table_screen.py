"""Table screen for viewing and managing table data."""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Header, Footer, Button, Static

from textualite.database.connection import DatabaseConnection
from textualite.database.query_executor import QueryExecutor
from textualite.widgets.results_view import ResultsViewWidget, PageChanged, PageSizeChanged
from textualite.widgets.dialogs import ErrorDialog, ConfirmDialog
from textual import on


class TableScreen(Screen):
    """Screen for viewing full table data with CRUD operations."""

    DEFAULT_CSS = """
    TableScreen {
        layout: vertical;
    }

    #table-header {
        dock: top;
        height: 3;
        background: $primary;
        padding: 0 2;
    }

    #table-title {
        width: 1fr;
        content-align: left middle;
        text-style: bold;
    }

    #table-actions {
        width: auto;
        height: 3;
        align: right middle;
    }

    #table-actions Button {
        margin: 0 1;
    }

    #table-content {
        width: 100%;
        height: 1fr;
    }
    """

    def __init__(
        self,
        connection: DatabaseConnection,
        table_name: str,
        **kwargs
    ) -> None:
        """Initialize table screen.

        Args:
            connection: Active database connection
            table_name: Name of the table to display
        """
        super().__init__(**kwargs)
        self.connection = connection
        self.table_name = table_name
        self.query_executor = QueryExecutor(connection)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header()

        with Horizontal(id="table-header"):
            yield Static(f"Table: {self.table_name}", id="table-title")
            with Horizontal(id="table-actions"):
                yield Button("Refresh", id="refresh-table", variant="primary")
                yield Button("Delete Table", id="delete-table", variant="error")
                yield Button("Close", id="close-table", variant="default")

        with Vertical(id="table-content"):
            yield ResultsViewWidget(id="table-results")

        yield Footer()

    def on_mount(self) -> None:
        """Handle screen mount event."""
        self._load_table_data()

    def _load_table_data(self, page: int = 1) -> None:
        """Load table data.

        Args:
            page: Page number to load
        """
        results_view = self.query_one("#table-results", ResultsViewWidget)

        try:
            result = self.query_executor.execute_table_select(
                self.table_name,
                page_number=page,
                page_size=results_view.page_size,
            )

            if result.success:
                results_view.display_results(result, page)
            else:
                self.app.push_screen(ErrorDialog(
                    result.error_message or "Unknown error",
                    "Failed to Load Table Data"
                ))

        except Exception as e:
            self.app.push_screen(ErrorDialog(str(e), "Failed to Load Table Data"))

    @on(Button.Pressed, "#refresh-table")
    def on_refresh_table(self) -> None:
        """Handle refresh button."""
        self._load_table_data(page=1)
        self.app.notify("Table refreshed", timeout=2)

    @on(Button.Pressed, "#close-table")
    def on_close_table(self) -> None:
        """Handle close button."""
        self.app.pop_screen()

    @on(Button.Pressed, "#delete-table")
    async def on_delete_table(self) -> None:
        """Handle delete table button."""
        confirmed = await self.app.push_screen_wait(
            ConfirmDialog(
                f"Are you sure you want to delete table '{self.table_name}'?\n\n"
                "This action cannot be undone!",
                "Delete Table"
            )
        )

        if confirmed:
            try:
                result = self.query_executor.execute(f"DROP TABLE [{self.table_name}]")

                if result.success:
                    self.app.notify(f"Table '{self.table_name}' deleted", timeout=3)
                    self.app.pop_screen()
                else:
                    self.app.push_screen(ErrorDialog(
                        result.error_message or "Unknown error",
                        "Failed to Delete Table"
                    ))

            except Exception as e:
                self.app.push_screen(ErrorDialog(str(e), "Failed to Delete Table"))

    @on(PageChanged)
    def on_page_changed(self, event: PageChanged) -> None:
        """Handle page change event.

        Args:
            event: Page changed event
        """
        self._load_table_data(page=event.page_number)

    @on(PageSizeChanged)
    def on_page_size_changed(self, event: PageSizeChanged) -> None:
        """Handle page size change event.

        Args:
            event: Page size changed event
        """
        self._load_table_data(page=1)
