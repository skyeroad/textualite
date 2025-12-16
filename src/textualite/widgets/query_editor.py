"""SQL query editor widget with syntax highlighting."""

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.message import Message
from textual.widgets import TextArea, Static


class QueryExecuted(Message):
    """Message posted when a query should be executed."""

    def __init__(self, query: str) -> None:
        """Initialize message.

        Args:
            query: SQL query to execute
        """
        self.query = query
        super().__init__()


class QueryEditorWidget(Container):
    """SQL query editor with syntax highlighting."""

    BINDINGS = [
        Binding("ctrl+enter", "execute_query", "Execute Query", show=True),
    ]

    DEFAULT_CSS = """
    QueryEditorWidget {
        border: solid $primary;
        width: 100%;
        height: 100%;
    }

    QueryEditorWidget Static {
        dock: top;
        height: 1;
        padding: 0 1;
        background: $primary-darken-1;
        color: $text;
    }

    QueryEditorWidget TextArea {
        width: 100%;
        height: 1fr;
    }
    """

    def __init__(self, **kwargs) -> None:
        """Initialize query editor widget."""
        super().__init__(**kwargs)
        self._text_area: TextArea | None = None

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Static("SQL Query Editor (Ctrl+Enter to execute)", id="editor-label")

        # Create TextArea for SQL editing
        try:
            # Try to create with SQL syntax highlighting
            text_area = TextArea.code_editor(language="sql")
        except Exception:
            # Fall back to plain text area if syntax highlighting fails
            text_area = TextArea()

        text_area.id = "query-input"
        text_area.show_line_numbers = True
        self._text_area = text_area
        yield text_area

    def action_execute_query(self) -> None:
        """Execute the current query."""
        if self._text_area:
            query = self._text_area.text.strip()
            if query:
                self.post_message(QueryExecuted(query))
            else:
                self.app.notify("No query to execute", severity="warning", timeout=3)

    def get_query(self) -> str:
        """Get the current query text.

        Returns:
            Current query text
        """
        if self._text_area:
            return self._text_area.text.strip()
        return ""

    def set_query(self, query: str) -> None:
        """Set the query text.

        Args:
            query: Query text to set
        """
        if self._text_area:
            self._text_area.text = query

    def clear_query(self) -> None:
        """Clear the query editor."""
        if self._text_area:
            self._text_area.clear()

    def focus_editor(self) -> None:
        """Focus the query editor."""
        if self._text_area:
            self._text_area.focus()

    def insert_text(self, text: str) -> None:
        """Insert text at cursor position.

        Args:
            text: Text to insert
        """
        if self._text_area:
            self._text_area.insert(text)

    def load_from_history(self, query: str) -> None:
        """Load a query from history.

        Args:
            query: Query to load
        """
        self.set_query(query)
        self.app.notify("Query loaded from history", timeout=2)
