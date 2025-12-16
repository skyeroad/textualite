"""Data models for database schema information."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ColumnInfo:
    """Information about a database column."""

    name: str
    type: str
    nullable: bool
    primary_key: bool
    default_value: Any = None

    def __str__(self) -> str:
        """Return string representation of column."""
        pk_marker = " PRIMARY KEY" if self.primary_key else ""
        null_marker = "" if self.nullable else " NOT NULL"
        return f"{self.name} {self.type}{pk_marker}{null_marker}"


@dataclass
class ForeignKey:
    """Information about a foreign key relationship."""

    column: str
    ref_table: str
    ref_column: str
    on_update: str = "NO ACTION"
    on_delete: str = "NO ACTION"

    def __str__(self) -> str:
        """Return string representation of foreign key."""
        return f"{self.column} -> {self.ref_table}.{self.ref_column}"


@dataclass
class IndexInfo:
    """Information about a database index."""

    name: str
    columns: list[str]
    unique: bool = False

    def __str__(self) -> str:
        """Return string representation of index."""
        unique_marker = "UNIQUE " if self.unique else ""
        cols = ", ".join(self.columns)
        return f"{unique_marker}INDEX {self.name} ({cols})"


@dataclass
class TableInfo:
    """Information about a database table."""

    name: str
    row_count: int = 0
    columns: list[ColumnInfo] = field(default_factory=list)
    foreign_keys: list[ForeignKey] = field(default_factory=list)
    indexes: list[IndexInfo] = field(default_factory=list)
    sql: str = ""  # CREATE TABLE statement

    def get_column(self, name: str) -> ColumnInfo | None:
        """Get column by name."""
        for col in self.columns:
            if col.name == name:
                return col
        return None

    def get_primary_keys(self) -> list[ColumnInfo]:
        """Get all primary key columns."""
        return [col for col in self.columns if col.primary_key]

    def get_column_names(self) -> list[str]:
        """Get list of column names."""
        return [col.name for col in self.columns]

    def __str__(self) -> str:
        """Return string representation of table."""
        return f"{self.name} ({self.row_count} rows, {len(self.columns)} columns)"


@dataclass
class DatabaseMetadata:
    """Complete database metadata."""

    tables: list[TableInfo] = field(default_factory=list)
    views: list[str] = field(default_factory=list)

    def get_table(self, name: str) -> TableInfo | None:
        """Get table by name."""
        for table in self.tables:
            if table.name == name:
                return table
        return None

    def get_table_names(self) -> list[str]:
        """Get list of table names."""
        return [table.name for table in self.tables]
