# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Textualite is a full-featured SQLite client for the terminal built with [Textual](https://textual.textualize.io/). It provides an interactive TUI for browsing databases, executing queries, and exporting data.

## Development Commands

### Running the Application

```bash
# Using the launcher script
./run.sh tests/fixtures/sample.db

# Without a database file (opens file picker)
./run.sh

# Using PYTHONPATH directly
PYTHONPATH=src python3 -m textualite tests/fixtures/sample.db

# After installing with pip
pip install -e .
textualite tests/fixtures/sample.db

# With light theme
./run.sh --theme light tests/fixtures/sample.db
```

### Development and Testing

```bash
# Create and activate virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install in development mode
pip install -e .

# Install development dependencies
pip install -e ".[dev]"

# Install optional SQL syntax highlighting dependencies
# Note: Use textual[syntax] instead of old tree-sitter-languages
pip install 'textual[syntax]'

# Run tests
pytest

# Run with Textual dev tools (live reloading)
textual run --dev src/textualite/__main__.py
```

**Important Notes:**
- The project now uses a virtual environment (`venv/`) which is automatically activated by `run.sh`
- SQL syntax highlighting requires `textual[syntax]` which includes tree-sitter-sql and other language parsers
- On macOS, you need to enable "Use Option as Meta key" in Terminal preferences for Alt+letter shortcuts to work

## Architecture Overview

### Application Structure

Textualite follows a layered architecture with clear separation of concerns:

**Application Layer** (`app.py`, `__main__.py`)
- `TextualiteSQLiteApp`: Main Textual app class that manages the application lifecycle
- Handles global bindings (Ctrl+O, Ctrl+Q, etc.) and theme management
- Manages single `DatabaseConnection` instance throughout app lifecycle
- Entry point in `__main__.py` parses CLI arguments and initializes the app

**Screen Layer** (`screens/`)
- `MainScreen`: Primary 3-panel layout (sidebar + query editor + results)
  - Implements panel navigation with Tab/Shift+Tab cycling and Alt+1/2/3 direct jumping
  - Uses `priority=True` bindings to intercept Tab before Textual's default handler
  - Tracks active panel via `current_panel_index` reactive property
- `TableScreen`: Full-table data viewing with pagination
- `SchemaScreen`: Database schema visualization
- Screens coordinate between widgets and handle message passing

**Widget Layer** (`widgets/`)
- `TableListWidget`: Sidebar showing all tables with metadata
  - Implements `focus_panel()` to focus the Tree widget for keyboard navigation
- `QueryEditorWidget`: SQL editor with syntax highlighting (requires `textual[syntax]`)
  - Uses `TextArea.code_editor(language="sql")` for syntax highlighting
  - Falls back to plain text if syntax dependencies not installed
- `ResultsViewWidget`: Paginated results display with navigation controls
  - Implements `focus_panel()` to focus the DataTable for keyboard navigation
- `SchemaViewer`: Shows table structure, foreign keys, indexes
- `FilePickerDialog`: Database file selection
- Widgets emit custom messages for inter-component communication

**Database Layer** (`database/`)
- `DatabaseConnection`: SQLite connection manager with context manager support
- `SchemaInspector`: Introspects database schema (tables, columns, foreign keys, indexes)
- `QueryExecutor`: Executes queries with automatic pagination using LIMIT/OFFSET
- `DataExporter`: Exports query results to CSV/JSON formats

**Models Layer** (`models/`)
- `TableInfo`, `ColumnInfo`, `ForeignKey`, `IndexInfo`: Schema metadata dataclasses
- `QueryResult`: Execution results with timing, row counts, error handling
- `QueryHistory`: Historical query tracking (planned feature)

**Settings Layer** (`settings.py`)
- `Settings`: Manages persistent user preferences in `~/.textualite/settings.json`
- Currently stores theme preference (dark/light)
- Automatically saves when theme changes (via `watch_theme()` reactive watcher)
- Loads saved preferences on app startup
- Generic get/set interface for future settings expansion

### Key Architectural Patterns

**Single Database Connection**
- Only one database can be open at a time
- Connection is managed at the app level and passed to screens/widgets
- When opening a new database, the old connection is properly closed first
- Connection lifecycle: `connect()` → use → `close()` or context manager pattern

**Message-Based Communication**
- Widgets emit custom messages (e.g., `TableSelected`, `QueryExecuted`, `PageChanged`)
- Parent screens listen with `@on(MessageType)` decorators
- This decouples widgets from their parents and enables reusability

**Reactive State Management**
- Uses Textual's `reactive` attributes for state that triggers UI updates
- Example: `current_database` in app triggers sub-title updates

**Pagination Architecture**
- `QueryExecutor` automatically adds `LIMIT` and `OFFSET` to SELECT queries
- Uses separate COUNT(*) query wrapped around original query to get total rows
- `ResultsViewWidget` manages current page, page size, and navigation
- Max display limit of 10,000 rows enforced (see `config.py::MAX_DISPLAY_ROWS`)

**Schema Introspection**
- `SchemaInspector` uses `PRAGMA` statements to read SQLite metadata
  - `PRAGMA table_list` for table names
  - `PRAGMA table_info(table_name)` for columns
  - `PRAGMA foreign_key_list(table_name)` for relationships
  - `PRAGMA index_list(table_name)` for indexes
- Results are converted to dataclass models for type safety

**Configuration & Settings**
- All constants centralized in `config.py`
- Includes: page sizes, timeouts, keyboard shortcuts, UI dimensions, SQL keywords
- Constants use Python's `Final` type for immutability
- User preferences (theme, etc.) stored in `~/.textualite/settings.json` via `settings.py`

**Keyboard Shortcuts**
- **Alt+letter combinations** for main actions (to avoid macOS Terminal conflicts)
  - Alt+O: Open database
  - Alt+C: Close database
  - Alt+T: Toggle theme
  - Alt+E: Export results
  - Alt+S: Show schema
  - Alt+Q: Quit
- **Panel navigation** in MainScreen:
  - Tab: Cycle to next panel (Sidebar → Query → Results)
  - Shift+Tab: Cycle to previous panel
  - Alt+1: Jump to sidebar
  - Alt+2: Jump to query editor
  - Alt+3: Jump to results view
- **Query execution**: Ctrl+Enter (widget-level binding in QueryEditorWidget)
- **Command palette**: Ctrl+P (Textual built-in)
- **Note**: On macOS Terminal, enable "Use Option as Meta key" in Settings → Profiles → Keyboard

### Database Transaction Handling

**Read Operations (SELECT)**
- Execute directly without explicit transactions
- Pagination added automatically if not present in query
- Results buffered in memory (limited by page size)

**Write Operations (INSERT, UPDATE, DELETE, CREATE, DROP, ALTER)**
- Auto-committed by `QueryExecutor._execute_write()`
- Rollback available via connection's context manager on exceptions
- No confirmation dialogs currently (planned for destructive operations)

### Widget Communication Flow

Example: User clicks table in sidebar → displays table data
1. User clicks table in `TableListWidget`
2. Widget emits `TableSelected` message with table name
3. `MainScreen.on_table_selected()` catches message
4. Screen generates `SELECT * FROM [table]` query
5. Screen updates `QueryEditorWidget` with query text
6. Screen calls `_execute_query()` which uses `QueryExecutor`
7. `QueryResult` passed to `ResultsViewWidget.display_results()`
8. Results rendered in DataTable with pagination controls

### CSS Theming

- Custom styles in `themes/custom.tcss`
- Uses Textual's CSS-like syntax for component styling
- Supports both dark and light themes via Textual's built-in themes
- Theme toggled with Ctrl+T, persists for session only

### Error Handling Strategy

- Database errors caught and displayed in `ErrorDialog` modal
- Query validation available via `QueryExecutor.validate_query()` (uses EXPLAIN)
- File not found, connection errors handled at connection level
- App-level try/catch around critical operations (opening DB, executing queries)

## Important Implementation Details

### Foreign Key Support
- Foreign keys enabled with `PRAGMA foreign_keys = ON` on connection
- Required for integrity constraints and relationship queries

### Row Factory
- `sqlite3.Row` factory set on connection for dict-like row access
- Enables `row["column_name"]` syntax instead of index-based access
- Results converted to plain dicts for JSON serialization

### Thread Safety
- Connection uses `check_same_thread=False` for Textual's async architecture
- Note: SQLite is still single-threaded, this just allows the connection to be used across Textual's event loop

### BLOB Handling
- BLOBs display byte count only, not actual content
- No binary data editing support (read-only)

### Pagination Limitations
- LIMIT/OFFSET approach not optimal for very large tables (poor performance on high offsets)
- Consider cursor-based pagination for future enhancements
- Total count query can be slow on complex queries (wraps in subquery)

## File Organization

```
src/textualite/
├── app.py                    # Main Textual app with global actions
├── __main__.py               # CLI entry point
├── config.py                 # Centralized configuration
├── settings.py               # User preferences persistence
├── models/
│   ├── database.py           # TableInfo, ColumnInfo, ForeignKey, IndexInfo
│   └── query_history.py      # Query history model (future)
├── database/
│   ├── connection.py         # DatabaseConnection class
│   ├── schema.py             # SchemaInspector for PRAGMA queries
│   ├── query_executor.py     # QueryExecutor with pagination
│   └── exporter.py           # CSV/JSON export
├── widgets/
│   ├── table_list.py         # Sidebar table list
│   ├── query_editor.py       # SQL editor with highlighting
│   ├── results_view.py       # Paginated DataTable
│   ├── schema_viewer.py      # Schema display widget
│   ├── file_picker.py        # File picker dialog
│   └── dialogs.py            # Modal dialogs (error, export, etc.)
├── screens/
│   ├── main_screen.py        # 3-panel main layout
│   ├── table_screen.py       # Full table view
│   └── schema_screen.py      # Schema visualization
└── themes/
    └── custom.tcss           # Custom Textual CSS
```

## Testing

- Sample database at `tests/fixtures/sample.db` for manual testing
- Use this database when developing new features
- Test both read (SELECT) and write (INSERT/UPDATE/DELETE) operations
- Verify pagination works correctly with different page sizes

## Common Development Scenarios

### Adding a New Widget
1. Create widget class in `widgets/` inheriting from Textual widget base
2. Define custom messages as nested classes if needed
3. Add to appropriate screen's `compose()` method
4. Wire up message handlers in parent screen with `@on()` decorators

### Adding a New Screen
1. Create screen class in `screens/` inheriting from `Screen`
2. Define layout in `compose()` method
3. Add navigation action in `app.py` or parent screen
4. Pass `DatabaseConnection` to screen if database access needed

### Modifying Query Execution
- Edit `QueryExecutor` in `database/query_executor.py`
- Ensure both `_execute_select()` and `_execute_write()` are considered
- Update `QueryResult` dataclass if new fields needed
- Test with sample database to verify behavior

### Adding Export Formats
- Add format to `config.py::EXPORT_FORMATS`
- Implement export method in `database/exporter.py`
- Update `ExportDialog` to include new format option
- Wire up in `MainScreen._export_data()`
