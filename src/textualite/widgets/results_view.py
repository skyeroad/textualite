"""Results view widget with DataTable and pagination."""

from textual import on
from textual.app import ComposeResult
from textual.containers import Container, Horizontal
from textual.message import Message
from textual.reactive import reactive
from textual.widgets import DataTable, Button, Static, Select

from textualite.config import PAGE_SIZE_PRESETS, DEFAULT_PAGE_SIZE
from textualite.database.query_executor import QueryResult


class PageChanged(Message):
    """Message posted when page number changes."""

    def __init__(self, page_number: int) -> None:
        """Initialize message.

        Args:
            page_number: New page number
        """
        self.page_number = page_number
        super().__init__()


class PageSizeChanged(Message):
    """Message posted when page size changes."""

    def __init__(self, page_size: int) -> None:
        """Initialize message.

        Args:
            page_size: New page size
        """
        self.page_size = page_size
        super().__init__()


class ResultsViewWidget(Container):
    """Widget displaying query results with pagination."""

    current_page: reactive[int] = reactive(1)
    page_size: reactive[int] = reactive(DEFAULT_PAGE_SIZE)
    total_rows: reactive[int] = reactive(0)

    DEFAULT_CSS = """
    ResultsViewWidget {
        border: solid $primary;
        width: 100%;
        height: 100%;
    }

    ResultsViewWidget DataTable {
        width: 100%;
        height: 1fr;
    }

    ResultsViewWidget .pagination-bar {
        dock: bottom;
        height: 3;
        background: $panel;
        border-top: solid $primary;
    }

    ResultsViewWidget .pagination-controls {
        width: auto;
        height: 3;
        align: center middle;
    }

    ResultsViewWidget Button {
        margin: 0 1;
        min-width: 10;
    }

    ResultsViewWidget .page-info {
        margin: 0 2;
        content-align: center middle;
    }

    ResultsViewWidget Select {
        width: 15;
        margin: 0 1;
    }

    ResultsViewWidget .empty-state {
        width: 100%;
        height: 100%;
        content-align: center middle;
        color: $text-muted;
    }
    """

    def __init__(self, **kwargs) -> None:
        """Initialize results view widget."""
        super().__init__(**kwargs)
        self._data_table: DataTable | None = None
        self._page_info: Static | None = None
        self._result: QueryResult | None = None

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        # DataTable for results
        table = DataTable(zebra_stripes=True, id="results-table")
        table.cursor_type = "row"
        self._data_table = table
        yield table

        # Pagination bar
        with Container(classes="pagination-bar"):
            with Horizontal(classes="pagination-controls"):
                yield Button("First", id="first-page", variant="default")
                yield Button("Previous", id="prev-page", variant="default")

                page_info = Static("Page 1 of 1 (0 rows)", classes="page-info")
                self._page_info = page_info
                yield page_info

                yield Button("Next", id="next-page", variant="default")
                yield Button("Last", id="last-page", variant="default")

                # Page size selector
                yield Select(
                    [(str(size), size) for size in PAGE_SIZE_PRESETS],
                    value=DEFAULT_PAGE_SIZE,
                    id="page-size-select",
                    allow_blank=False,
                )

    def display_results(self, result: QueryResult, page: int = 1) -> None:
        """Display query results.

        Args:
            result: QueryResult object with data
            page: Current page number
        """
        if not self._data_table:
            return

        self._result = result
        self.current_page = page
        self.total_rows = result.row_count

        # Clear existing data
        self._data_table.clear(columns=True)

        if not result.success:
            # Show error
            self._update_page_info()
            return

        if not result.rows:
            # No results
            self._update_page_info()
            return

        # Add columns
        for col_name in result.column_names:
            self._data_table.add_column(col_name, key=col_name)

        # Add rows
        for row_dict in result.rows:
            # Convert values to strings for display
            row_values = [
                self._format_value(row_dict.get(col, ""))
                for col in result.column_names
            ]
            self._data_table.add_row(*row_values)

        # Update pagination info
        self._update_page_info()

    def _format_value(self, value: any) -> str:
        """Format a value for display.

        Args:
            value: Value to format

        Returns:
            Formatted string
        """
        if value is None:
            return "[dim]NULL[/dim]"
        elif isinstance(value, (bytes, bytearray)):
            return f"[dim]<{len(value)} bytes>[/dim]"
        elif isinstance(value, str) and len(value) > 100:
            return value[:97] + "..."
        return str(value)

    def _update_page_info(self) -> None:
        """Update pagination information display."""
        if not self._page_info:
            return

        if self.total_rows == 0:
            self._page_info.update("No results")
            return

        total_pages = self.get_total_pages()
        start_row = (self.current_page - 1) * self.page_size + 1
        end_row = min(self.current_page * self.page_size, self.total_rows)

        info_text = (
            f"Page {self.current_page} of {total_pages} "
            f"(Rows {start_row}-{end_row} of {self.total_rows})"
        )
        self._page_info.update(info_text)

    def get_total_pages(self) -> int:
        """Calculate total number of pages.

        Returns:
            Total number of pages
        """
        if self.total_rows == 0:
            return 1
        return (self.total_rows + self.page_size - 1) // self.page_size

    @on(Button.Pressed, "#first-page")
    def on_first_page(self) -> None:
        """Handle first page button."""
        if self.current_page > 1:
            self.current_page = 1
            self.post_message(PageChanged(self.current_page))

    @on(Button.Pressed, "#prev-page")
    def on_prev_page(self) -> None:
        """Handle previous page button."""
        if self.current_page > 1:
            self.current_page -= 1
            self.post_message(PageChanged(self.current_page))

    @on(Button.Pressed, "#next-page")
    def on_next_page(self) -> None:
        """Handle next page button."""
        total_pages = self.get_total_pages()
        if self.current_page < total_pages:
            self.current_page += 1
            self.post_message(PageChanged(self.current_page))

    @on(Button.Pressed, "#last-page")
    def on_last_page(self) -> None:
        """Handle last page button."""
        total_pages = self.get_total_pages()
        if self.current_page < total_pages:
            self.current_page = total_pages
            self.post_message(PageChanged(self.current_page))

    @on(Select.Changed, "#page-size-select")
    def on_page_size_changed(self, event: Select.Changed) -> None:
        """Handle page size change.

        Args:
            event: Select changed event
        """
        if event.value != Select.BLANK:
            self.page_size = int(event.value)
            self.current_page = 1  # Reset to first page
            self.post_message(PageSizeChanged(self.page_size))

    def clear_results(self) -> None:
        """Clear the results table."""
        if self._data_table:
            self._data_table.clear(columns=True)

        self.current_page = 1
        self.total_rows = 0
        self._result = None
        self._update_page_info()

    def get_current_result(self) -> QueryResult | None:
        """Get the current query result.

        Returns:
            Current QueryResult or None
        """
        return self._result

    def show_message(self, message: str) -> None:
        """Show a message in the results view.

        Args:
            message: Message to display
        """
        if self._data_table:
            self._data_table.clear(columns=True)

        if self._page_info:
            self._page_info.update(message)

    def focus_panel(self) -> None:
        """Focus the primary widget in this panel (the data table)."""
        if self._data_table:
            self._data_table.focus()
