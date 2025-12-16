"""Table list widget for displaying database tables."""

from textual import on
from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.message import Message
from textual.reactive import reactive
from textual.widgets import Tree, Input, Static
from textual.widgets.tree import TreeNode

from textualite.models.database import TableInfo


class TableSelected(Message):
    """Message posted when a table is selected."""

    def __init__(self, table_name: str) -> None:
        """Initialize message.

        Args:
            table_name: Name of the selected table
        """
        self.table_name = table_name
        super().__init__()


class TableListWidget(VerticalScroll):
    """Widget displaying list of database tables."""

    tables: reactive[list[TableInfo]] = reactive(list, recompose=True)
    filter_text: reactive[str] = reactive("", recompose=True)

    DEFAULT_CSS = """
    TableListWidget {
        border: solid $primary;
        width: 100%;
        height: 100%;
    }

    TableListWidget Tree {
        width: 100%;
        height: 1fr;
    }

    TableListWidget Input {
        margin: 0 1;
        border: solid $primary-lighten-1;
    }

    TableListWidget .empty-state {
        width: 100%;
        height: 100%;
        content-align: center middle;
        color: $text-muted;
    }
    """

    def __init__(self, **kwargs) -> None:
        """Initialize table list widget."""
        super().__init__(**kwargs)
        self._tree: Tree[str] | None = None

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        if not self.tables:
            yield Static("No tables", classes="empty-state")
            return

        # Search input
        yield Input(placeholder="Filter tables...", id="table-filter")

        # Tree for tables
        tree: Tree[str] = Tree("Tables", id="table-tree")
        tree.show_root = False
        tree.show_guides = True
        tree.guide_depth = 2

        # Add tables to tree
        filtered_tables = self._get_filtered_tables()

        for table in filtered_tables:
            label = f"[bold]{table.name}[/bold] ({table.row_count} rows)"
            node = tree.root.add(label, data=table.name)

            # Add column count as child
            col_label = f"  Columns: {len(table.columns)}"
            node.add_leaf(col_label)

            # Add foreign key count if any
            if table.foreign_keys:
                fk_label = f"  Foreign Keys: {len(table.foreign_keys)}"
                node.add_leaf(fk_label)

            # Add index count if any
            if table.indexes:
                idx_label = f"  Indexes: {len(table.indexes)}"
                node.add_leaf(idx_label)

        self._tree = tree
        yield tree

    def _get_filtered_tables(self) -> list[TableInfo]:
        """Get filtered list of tables based on search text.

        Returns:
            Filtered list of TableInfo objects
        """
        if not self.filter_text:
            return self.tables

        filter_lower = self.filter_text.lower()
        return [
            table for table in self.tables
            if filter_lower in table.name.lower()
        ]

    @on(Tree.NodeSelected)
    def on_tree_node_selected(self, event: Tree.NodeSelected[str]) -> None:
        """Handle tree node selection.

        Args:
            event: Node selected event
        """
        # Only handle selection of table nodes (not child nodes)
        if event.node.data:
            self.post_message(TableSelected(event.node.data))

    @on(Input.Changed, "#table-filter")
    def on_filter_changed(self, event: Input.Changed) -> None:
        """Handle filter text changes.

        Args:
            event: Input changed event
        """
        self.filter_text = event.value

    def set_tables(self, tables: list[TableInfo]) -> None:
        """Update the list of tables.

        Args:
            tables: New list of TableInfo objects
        """
        self.tables = tables

    def get_selected_table(self) -> str | None:
        """Get the currently selected table name.

        Returns:
            Selected table name or None
        """
        if self._tree and self._tree.cursor_node:
            return self._tree.cursor_node.data
        return None

    def select_table(self, table_name: str) -> None:
        """Programmatically select a table.

        Args:
            table_name: Name of table to select
        """
        if not self._tree:
            return

        # Find and select the node with matching data
        for node in self._tree.root.children:
            if node.data == table_name:
                self._tree.select_node(node)
                node.expand()
                break

    def refresh_tables(self) -> None:
        """Force a refresh of the table list."""
        self.refresh(recompose=True)

    def focus_panel(self) -> None:
        """Focus the primary widget in this panel (the tree)."""
        if self._tree:
            self._tree.focus()
