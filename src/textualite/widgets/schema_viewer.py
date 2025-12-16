"""Schema viewer widget for displaying table structure and relationships."""

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Static, Tree, DataTable
from textual.widgets.tree import TreeNode

from textualite.models.database import TableInfo


class SchemaViewerWidget(VerticalScroll):
    """Widget for displaying table schema and relationships."""

    DEFAULT_CSS = """
    SchemaViewerWidget {
        border: solid $primary;
        width: 100%;
        height: 100%;
        background: $surface;
    }

    SchemaViewerWidget Static {
        width: 100%;
        padding: 1 2;
    }

    SchemaViewerWidget .schema-section {
        margin: 1 0;
        padding: 1;
        border: solid $primary-lighten-1;
    }

    SchemaViewerWidget .section-title {
        background: $primary;
        padding: 0 1;
        color: $text;
        text-style: bold;
    }

    SchemaViewerWidget DataTable {
        width: 100%;
        height: auto;
        margin: 1 0;
    }
    """

    def __init__(self, **kwargs) -> None:
        """Initialize schema viewer widget."""
        super().__init__(**kwargs)
        self._current_table: TableInfo | None = None

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Static("No table selected", id="schema-content")

    def display_table_schema(self, table_info: TableInfo) -> None:
        """Display schema for a table.

        Args:
            table_info: TableInfo object with metadata
        """
        self._current_table = table_info

        # Build schema display
        content = []

        # Table header
        content.append(f"[bold cyan]Table: {table_info.name}[/bold cyan]")
        content.append(f"Rows: {table_info.row_count}")
        content.append("")

        # Columns section
        content.append("[bold yellow]Columns:[/bold yellow]")
        content.append("─" * 60)

        for col in table_info.columns:
            pk_marker = " [red]★ PK[/red]" if col.primary_key else ""
            null_marker = "" if col.nullable else " [cyan]NOT NULL[/cyan]"
            default_marker = f" [dim]DEFAULT {col.default_value}[/dim]" if col.default_value else ""

            col_line = f"  • {col.name:20s} {col.type:15s}{pk_marker}{null_marker}{default_marker}"
            content.append(col_line)

        content.append("")

        # Foreign keys section
        if table_info.foreign_keys:
            content.append("[bold yellow]Foreign Keys:[/bold yellow]")
            content.append("─" * 60)

            for fk in table_info.foreign_keys:
                fk_line = f"  • {fk.column} → {fk.ref_table}.{fk.ref_column}"
                if fk.on_delete != "NO ACTION":
                    fk_line += f" [dim]ON DELETE {fk.on_delete}[/dim]"
                if fk.on_update != "NO ACTION":
                    fk_line += f" [dim]ON UPDATE {fk.on_update}[/dim]"
                content.append(fk_line)

            content.append("")

        # Indexes section
        if table_info.indexes:
            content.append("[bold yellow]Indexes:[/bold yellow]")
            content.append("─" * 60)

            for idx in table_info.indexes:
                unique_marker = " [green]UNIQUE[/green]" if idx.unique else ""
                idx_line = f"  • {idx.name}{unique_marker} ({', '.join(idx.columns)})"
                content.append(idx_line)

            content.append("")

        # SQL section
        if table_info.sql:
            content.append("[bold yellow]CREATE TABLE Statement:[/bold yellow]")
            content.append("─" * 60)
            # Format SQL nicely
            sql_lines = table_info.sql.split("\n")
            for line in sql_lines:
                content.append(f"  {line}")

        # Update display
        schema_content = self.query_one("#schema-content", Static)
        schema_content.update("\n".join(content))

    def display_database_relationships(self, tables: list[TableInfo]) -> None:
        """Display relationships between all tables.

        Args:
            tables: List of TableInfo objects
        """
        content = []

        content.append("[bold cyan]Database Schema Overview[/bold cyan]")
        content.append("=" * 60)
        content.append("")

        # Build relationship map
        relationships: dict[str, list[tuple[str, str, str]]] = {}

        for table in tables:
            relationships[table.name] = []
            for fk in table.foreign_keys:
                relationships[table.name].append((fk.column, fk.ref_table, fk.ref_column))

        # Display tables and relationships
        for table in tables:
            content.append(f"[bold]{table.name}[/bold] ({table.row_count} rows)")
            content.append("│")

            # Show columns
            for col in table.columns:
                pk = "★" if col.primary_key else " "
                content.append(f"├─ {pk} {col.name}: {col.type}")

            # Show relationships
            if table.name in relationships and relationships[table.name]:
                content.append("│")
                content.append("└─ [yellow]References:[/yellow]")
                for col, ref_table, ref_col in relationships[table.name]:
                    content.append(f"   └─ {col} → {ref_table}.{ref_col}")

            content.append("")

        # Update display
        schema_content = self.query_one("#schema-content", Static)
        schema_content.update("\n".join(content))

    def clear_schema(self) -> None:
        """Clear the schema display."""
        schema_content = self.query_one("#schema-content", Static)
        schema_content.update("No table selected")
        self._current_table = None

    def get_current_table(self) -> TableInfo | None:
        """Get the currently displayed table.

        Returns:
            Current TableInfo or None
        """
        return self._current_table
