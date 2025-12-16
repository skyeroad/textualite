"""Schema inspection utilities for SQLite databases."""

import sqlite3
from typing import Any

from textualite.database.connection import DatabaseConnection
from textualite.models.database import (
    TableInfo,
    ColumnInfo,
    ForeignKey,
    IndexInfo,
    DatabaseMetadata,
)


class SchemaInspector:
    """Inspects SQLite database schema to extract metadata."""

    def __init__(self, connection: DatabaseConnection) -> None:
        """Initialize schema inspector.

        Args:
            connection: Active database connection
        """
        self.connection = connection

    def get_all_tables(self) -> list[str]:
        """Get list of all table names in the database.

        Returns:
            List of table names
        """
        cursor = self.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        return [row["name"] for row in cursor.fetchall()]

    def get_all_views(self) -> list[str]:
        """Get list of all view names in the database.

        Returns:
            List of view names
        """
        cursor = self.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='view' ORDER BY name"
        )
        return [row["name"] for row in cursor.fetchall()]

    def get_table_row_count(self, table_name: str) -> int:
        """Get the number of rows in a table.

        Args:
            table_name: Name of the table

        Returns:
            Row count
        """
        try:
            cursor = self.connection.execute(f"SELECT COUNT(*) as count FROM [{table_name}]")
            row = cursor.fetchone()
            return row["count"] if row else 0
        except sqlite3.Error:
            return 0

    def get_table_columns(self, table_name: str) -> list[ColumnInfo]:
        """Get column information for a table.

        Args:
            table_name: Name of the table

        Returns:
            List of ColumnInfo objects
        """
        cursor = self.connection.execute(f"PRAGMA table_info([{table_name}])")
        columns = []

        for row in cursor.fetchall():
            column = ColumnInfo(
                name=row["name"],
                type=row["type"] or "TEXT",
                nullable=not bool(row["notnull"]),
                primary_key=bool(row["pk"]),
                default_value=row["dflt_value"],
            )
            columns.append(column)

        return columns

    def get_table_foreign_keys(self, table_name: str) -> list[ForeignKey]:
        """Get foreign key information for a table.

        Args:
            table_name: Name of the table

        Returns:
            List of ForeignKey objects
        """
        cursor = self.connection.execute(f"PRAGMA foreign_key_list([{table_name}])")
        foreign_keys = []

        for row in cursor.fetchall():
            fk = ForeignKey(
                column=row["from"],
                ref_table=row["table"],
                ref_column=row["to"],
                on_update=row["on_update"],
                on_delete=row["on_delete"],
            )
            foreign_keys.append(fk)

        return foreign_keys

    def get_table_indexes(self, table_name: str) -> list[IndexInfo]:
        """Get index information for a table.

        Args:
            table_name: Name of the table

        Returns:
            List of IndexInfo objects
        """
        cursor = self.connection.execute(f"PRAGMA index_list([{table_name}])")
        indexes = []

        for row in cursor.fetchall():
            index_name = row["name"]
            unique = bool(row["unique"])

            # Get columns in the index
            col_cursor = self.connection.execute(f"PRAGMA index_info([{index_name}])")
            columns = [col_row["name"] for col_row in col_cursor.fetchall()]

            index = IndexInfo(
                name=index_name,
                columns=columns,
                unique=unique,
            )
            indexes.append(index)

        return indexes

    def get_table_sql(self, table_name: str) -> str:
        """Get the CREATE TABLE SQL statement.

        Args:
            table_name: Name of the table

        Returns:
            CREATE TABLE statement
        """
        cursor = self.connection.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        row = cursor.fetchone()
        return row["sql"] if row else ""

    def get_table_info(self, table_name: str) -> TableInfo:
        """Get complete table information.

        Args:
            table_name: Name of the table

        Returns:
            TableInfo object with complete metadata
        """
        return TableInfo(
            name=table_name,
            row_count=self.get_table_row_count(table_name),
            columns=self.get_table_columns(table_name),
            foreign_keys=self.get_table_foreign_keys(table_name),
            indexes=self.get_table_indexes(table_name),
            sql=self.get_table_sql(table_name),
        )

    def get_database_metadata(self) -> DatabaseMetadata:
        """Get complete database metadata.

        Returns:
            DatabaseMetadata object with all tables and views
        """
        table_names = self.get_all_tables()
        tables = [self.get_table_info(name) for name in table_names]
        views = self.get_all_views()

        return DatabaseMetadata(
            tables=tables,
            views=views,
        )

    def get_table_relationships(self) -> dict[str, list[tuple[str, str]]]:
        """Get relationships between tables based on foreign keys.

        Returns:
            Dictionary mapping table names to list of (ref_table, column) tuples
        """
        relationships: dict[str, list[tuple[str, str]]] = {}

        for table_name in self.get_all_tables():
            foreign_keys = self.get_table_foreign_keys(table_name)
            if foreign_keys:
                relationships[table_name] = [
                    (fk.ref_table, fk.column) for fk in foreign_keys
                ]

        return relationships

    def search_tables(self, search_term: str) -> list[str]:
        """Search for tables by name.

        Args:
            search_term: Search term (case-insensitive)

        Returns:
            List of matching table names
        """
        all_tables = self.get_all_tables()
        search_lower = search_term.lower()
        return [name for name in all_tables if search_lower in name.lower()]

    def get_column_names(self, table_name: str) -> list[str]:
        """Get just the column names for a table.

        Args:
            table_name: Name of the table

        Returns:
            List of column names
        """
        columns = self.get_table_columns(table_name)
        return [col.name for col in columns]
