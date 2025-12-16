"""Reusable dialog widgets."""

from textual.app import ComposeResult
from textual.containers import Grid, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Input, Select, Static
from textual import on


class ConfirmDialog(ModalScreen[bool]):
    """Confirmation dialog for destructive operations."""

    DEFAULT_CSS = """
    ConfirmDialog {
        align: center middle;
    }

    ConfirmDialog > Vertical {
        width: 60;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }

    ConfirmDialog Label {
        width: 100%;
        content-align: center middle;
        margin: 1 0;
    }

    ConfirmDialog Grid {
        width: 100%;
        height: auto;
        grid-size: 2 1;
        grid-gutter: 1;
        margin-top: 1;
    }

    ConfirmDialog Button {
        width: 100%;
    }
    """

    def __init__(self, message: str, title: str = "Confirm", **kwargs) -> None:
        """Initialize confirm dialog.

        Args:
            message: Confirmation message
            title: Dialog title
        """
        super().__init__(**kwargs)
        self.message = message
        self.title = title

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Vertical():
            yield Label(f"[bold]{self.title}[/bold]")
            yield Label(self.message)
            with Grid():
                yield Button("Yes", variant="error", id="confirm-yes")
                yield Button("No", variant="primary", id="confirm-no")

    @on(Button.Pressed, "#confirm-yes")
    def on_confirm_yes(self) -> None:
        """Handle yes button."""
        self.dismiss(True)

    @on(Button.Pressed, "#confirm-no")
    def on_confirm_no(self) -> None:
        """Handle no button."""
        self.dismiss(False)


class InputDialog(ModalScreen[str | None]):
    """Input dialog for single-field text input."""

    DEFAULT_CSS = """
    InputDialog {
        align: center middle;
    }

    InputDialog > Vertical {
        width: 60;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }

    InputDialog Label {
        width: 100%;
        margin: 1 0;
    }

    InputDialog Input {
        width: 100%;
        margin: 1 0;
    }

    InputDialog Grid {
        width: 100%;
        height: auto;
        grid-size: 2 1;
        grid-gutter: 1;
        margin-top: 1;
    }

    InputDialog Button {
        width: 100%;
    }
    """

    def __init__(
        self,
        prompt: str,
        title: str = "Input",
        default: str = "",
        **kwargs
    ) -> None:
        """Initialize input dialog.

        Args:
            prompt: Prompt message
            title: Dialog title
            default: Default input value
        """
        super().__init__(**kwargs)
        self.prompt = prompt
        self.title = title
        self.default = default

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Vertical():
            yield Label(f"[bold]{self.title}[/bold]")
            yield Label(self.prompt)
            yield Input(value=self.default, id="input-field")
            with Grid():
                yield Button("OK", variant="primary", id="input-ok")
                yield Button("Cancel", variant="default", id="input-cancel")

    def on_mount(self) -> None:
        """Focus input field on mount."""
        self.query_one("#input-field", Input).focus()

    @on(Button.Pressed, "#input-ok")
    def on_input_ok(self) -> None:
        """Handle OK button."""
        input_field = self.query_one("#input-field", Input)
        self.dismiss(input_field.value)

    @on(Button.Pressed, "#input-cancel")
    def on_input_cancel(self) -> None:
        """Handle cancel button."""
        self.dismiss(None)

    @on(Input.Submitted, "#input-field")
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission (Enter key)."""
        self.dismiss(event.value)


class ErrorDialog(ModalScreen[None]):
    """Error message dialog."""

    DEFAULT_CSS = """
    ErrorDialog {
        align: center middle;
    }

    ErrorDialog > Vertical {
        width: 70;
        height: auto;
        background: $panel;
        border: thick $error;
        padding: 1 2;
    }

    ErrorDialog .error-title {
        width: 100%;
        content-align: center middle;
        color: $error;
        margin: 1 0;
    }

    ErrorDialog .error-message {
        width: 100%;
        margin: 1 0;
        color: $text;
    }

    ErrorDialog Button {
        width: 100%;
        margin-top: 1;
    }
    """

    def __init__(self, message: str, title: str = "Error", **kwargs) -> None:
        """Initialize error dialog.

        Args:
            message: Error message
            title: Dialog title
        """
        super().__init__(**kwargs)
        self.message = message
        self.title = title

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Vertical():
            yield Static(f"[bold]{self.title}[/bold]", classes="error-title")
            yield Static(self.message, classes="error-message")
            yield Button("Close", variant="error", id="error-close")

    @on(Button.Pressed, "#error-close")
    def on_error_close(self) -> None:
        """Handle close button."""
        self.dismiss()


class ExportDialog(ModalScreen[tuple[str, str] | None]):
    """Export options dialog."""

    DEFAULT_CSS = """
    ExportDialog {
        align: center middle;
    }

    ExportDialog > Vertical {
        width: 60;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }

    ExportDialog Label {
        width: 100%;
        margin: 1 0;
    }

    ExportDialog Select {
        width: 100%;
        margin: 1 0;
    }

    ExportDialog Input {
        width: 100%;
        margin: 1 0;
    }

    ExportDialog Grid {
        width: 100%;
        height: auto;
        grid-size: 2 1;
        grid-gutter: 1;
        margin-top: 1;
    }

    ExportDialog Button {
        width: 100%;
    }
    """

    def __init__(self, default_filename: str = "export", **kwargs) -> None:
        """Initialize export dialog.

        Args:
            default_filename: Default filename (without extension)
        """
        super().__init__(**kwargs)
        self.default_filename = default_filename

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Vertical():
            yield Label("[bold]Export Data[/bold]")
            yield Label("Select export format:")
            yield Select(
                [("CSV", "csv"), ("JSON", "json")],
                value="csv",
                id="format-select",
                allow_blank=False,
            )
            yield Label("Filename:")
            yield Input(value=self.default_filename, id="filename-input")
            with Grid():
                yield Button("Export", variant="primary", id="export-ok")
                yield Button("Cancel", variant="default", id="export-cancel")

    @on(Button.Pressed, "#export-ok")
    def on_export_ok(self) -> None:
        """Handle export button."""
        format_select = self.query_one("#format-select", Select)
        filename_input = self.query_one("#filename-input", Input)

        if format_select.value == Select.BLANK:
            self.app.notify("Please select a format", severity="error")
            return

        if not filename_input.value:
            self.app.notify("Please enter a filename", severity="error")
            return

        self.dismiss((str(format_select.value), filename_input.value))

    @on(Button.Pressed, "#export-cancel")
    def on_export_cancel(self) -> None:
        """Handle cancel button."""
        self.dismiss(None)


class TableCreateDialog(ModalScreen[tuple[str, list[tuple[str, str]]] | None]):
    """Dialog for creating a new table."""

    DEFAULT_CSS = """
    TableCreateDialog {
        align: center middle;
    }

    TableCreateDialog > Vertical {
        width: 70;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }

    TableCreateDialog Label {
        width: 100%;
        margin: 1 0;
    }

    TableCreateDialog Input {
        width: 100%;
        margin: 1 0;
    }

    TableCreateDialog Grid {
        width: 100%;
        height: auto;
        grid-size: 2 1;
        grid-gutter: 1;
        margin-top: 1;
    }

    TableCreateDialog Button {
        width: 100%;
    }
    """

    def __init__(self, **kwargs) -> None:
        """Initialize table create dialog."""
        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Vertical():
            yield Label("[bold]Create Table[/bold]")
            yield Label("Table name:")
            yield Input(placeholder="table_name", id="table-name")
            yield Label("Column definitions (one per line: name TYPE):")
            yield Input(
                placeholder="id INTEGER PRIMARY KEY\nname TEXT NOT NULL",
                id="column-defs",
            )
            with Grid():
                yield Button("Create", variant="primary", id="create-ok")
                yield Button("Cancel", variant="default", id="create-cancel")

    @on(Button.Pressed, "#create-ok")
    def on_create_ok(self) -> None:
        """Handle create button."""
        table_name = self.query_one("#table-name", Input).value
        column_defs = self.query_one("#column-defs", Input).value

        if not table_name:
            self.app.notify("Please enter a table name", severity="error")
            return

        if not column_defs:
            self.app.notify("Please enter column definitions", severity="error")
            return

        # Parse column definitions (simplified)
        columns = []
        for line in column_defs.split("\n"):
            line = line.strip()
            if line:
                parts = line.split(maxsplit=1)
                if len(parts) >= 2:
                    columns.append((parts[0], parts[1]))

        if not columns:
            self.app.notify("Invalid column definitions", severity="error")
            return

        self.dismiss((table_name, columns))

    @on(Button.Pressed, "#create-cancel")
    def on_create_cancel(self) -> None:
        """Handle cancel button."""
        self.dismiss(None)


class ColumnDialog(ModalScreen[tuple[str, str] | None]):
    """Dialog for adding a column to a table."""

    DEFAULT_CSS = """
    ColumnDialog {
        align: center middle;
    }

    ColumnDialog > Vertical {
        width: 60;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }

    ColumnDialog Label {
        width: 100%;
        margin: 1 0;
    }

    ColumnDialog Input {
        width: 100%;
        margin: 1 0;
    }

    ColumnDialog Grid {
        width: 100%;
        height: auto;
        grid-size: 2 1;
        grid-gutter: 1;
        margin-top: 1;
    }

    ColumnDialog Button {
        width: 100%;
    }
    """

    def __init__(self, table_name: str, **kwargs) -> None:
        """Initialize column dialog.

        Args:
            table_name: Name of the table
        """
        super().__init__(**kwargs)
        self.table_name = table_name

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Vertical():
            yield Label(f"[bold]Add Column to {self.table_name}[/bold]")
            yield Label("Column name:")
            yield Input(placeholder="column_name", id="column-name")
            yield Label("Column type:")
            yield Input(placeholder="TEXT", id="column-type")
            with Grid():
                yield Button("Add", variant="primary", id="column-ok")
                yield Button("Cancel", variant="default", id="column-cancel")

    @on(Button.Pressed, "#column-ok")
    def on_column_ok(self) -> None:
        """Handle add button."""
        column_name = self.query_one("#column-name", Input).value
        column_type = self.query_one("#column-type", Input).value

        if not column_name:
            self.app.notify("Please enter a column name", severity="error")
            return

        if not column_type:
            column_type = "TEXT"

        self.dismiss((column_name, column_type))

    @on(Button.Pressed, "#column-cancel")
    def on_column_cancel(self) -> None:
        """Handle cancel button."""
        self.dismiss(None)
