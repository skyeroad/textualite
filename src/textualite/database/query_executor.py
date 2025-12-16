"""Query execution with pagination support."""

import sqlite3
import time
from dataclasses import dataclass, field
from typing import Any

from textualite.database.connection import DatabaseConnection
from textualite.config import QUERY_TIMEOUT, MAX_DISPLAY_ROWS


@dataclass
class QueryResult:
    """Result of a query execution."""

    success: bool
    rows: list[dict[str, Any]] = field(default_factory=list)
    column_names: list[str] = field(default_factory=list)
    row_count: int = 0
    execution_time: float = 0.0
    error_message: str | None = None
    is_select: bool = True
    affected_rows: int = 0

    def __bool__(self) -> bool:
        """Return True if query was successful."""
        return self.success


class QueryExecutor:
    """Executes SQL queries with pagination support."""

    def __init__(self, connection: DatabaseConnection) -> None:
        """Initialize query executor.

        Args:
            connection: Active database connection
        """
        self.connection = connection

    def execute(
        self,
        query: str,
        parameters: tuple[Any, ...] | None = None,
        page_number: int = 1,
        page_size: int = 50,
    ) -> QueryResult:
        """Execute a SQL query with pagination.

        Args:
            query: SQL query string
            parameters: Optional query parameters
            page_number: Page number (1-indexed)
            page_size: Number of rows per page

        Returns:
            QueryResult object with execution results
        """
        start_time = time.time()
        query_stripped = query.strip()

        # Check if it's a SELECT query
        is_select = query_stripped.upper().startswith("SELECT")

        try:
            if is_select:
                return self._execute_select(
                    query, parameters, page_number, page_size, start_time
                )
            else:
                return self._execute_write(query, parameters, start_time)

        except sqlite3.Error as e:
            execution_time = time.time() - start_time
            return QueryResult(
                success=False,
                error_message=str(e),
                execution_time=execution_time,
                is_select=is_select,
            )
        except Exception as e:
            execution_time = time.time() - start_time
            return QueryResult(
                success=False,
                error_message=f"Unexpected error: {e}",
                execution_time=execution_time,
                is_select=is_select,
            )

    def _execute_select(
        self,
        query: str,
        parameters: tuple[Any, ...] | None,
        page_number: int,
        page_size: int,
        start_time: float,
    ) -> QueryResult:
        """Execute a SELECT query with pagination.

        Args:
            query: SQL query string
            parameters: Optional query parameters
            page_number: Page number (1-indexed)
            page_size: Number of rows per page
            start_time: Query start time

        Returns:
            QueryResult object
        """
        # Calculate LIMIT and OFFSET
        offset = (page_number - 1) * page_size
        limit = min(page_size, MAX_DISPLAY_ROWS)

        # Add pagination if not already present
        paginated_query = self._add_pagination(query, limit, offset)

        # Execute query
        if parameters:
            cursor = self.connection.execute(paginated_query, parameters)
        else:
            cursor = self.connection.execute(paginated_query)

        # Fetch results
        rows = cursor.fetchall()

        # Convert sqlite3.Row to dict
        row_dicts = [dict(row) for row in rows]

        # Get column names
        column_names = [desc[0] for desc in cursor.description] if cursor.description else []

        # Get total row count for the original query
        total_count = self._get_total_count(query, parameters)

        execution_time = time.time() - start_time

        return QueryResult(
            success=True,
            rows=row_dicts,
            column_names=column_names,
            row_count=total_count,
            execution_time=execution_time,
            is_select=True,
        )

    def _execute_write(
        self,
        query: str,
        parameters: tuple[Any, ...] | None,
        start_time: float,
    ) -> QueryResult:
        """Execute a write query (INSERT, UPDATE, DELETE, etc.).

        Args:
            query: SQL query string
            parameters: Optional query parameters
            start_time: Query start time

        Returns:
            QueryResult object
        """
        if parameters:
            cursor = self.connection.execute(query, parameters)
        else:
            cursor = self.connection.execute(query)

        affected_rows = cursor.rowcount
        self.connection.commit()

        execution_time = time.time() - start_time

        return QueryResult(
            success=True,
            row_count=0,
            execution_time=execution_time,
            is_select=False,
            affected_rows=affected_rows,
        )

    def _add_pagination(self, query: str, limit: int, offset: int) -> str:
        """Add LIMIT and OFFSET to a query if not present.

        Args:
            query: Original SQL query
            limit: Maximum number of rows to return
            offset: Number of rows to skip

        Returns:
            Query with pagination
        """
        query_upper = query.upper()

        # Check if LIMIT already exists
        if "LIMIT" in query_upper:
            # Query already has pagination, return as-is
            return query

        # Add LIMIT and OFFSET
        return f"{query.rstrip(';')} LIMIT {limit} OFFSET {offset}"

    def _get_total_count(self, query: str, parameters: tuple[Any, ...] | None) -> int:
        """Get total row count for a SELECT query.

        Args:
            query: Original SQL query
            parameters: Optional query parameters

        Returns:
            Total number of rows
        """
        try:
            # Wrap query in COUNT(*)
            count_query = f"SELECT COUNT(*) as count FROM ({query.rstrip(';')}) AS subquery"

            if parameters:
                cursor = self.connection.execute(count_query, parameters)
            else:
                cursor = self.connection.execute(count_query)

            row = cursor.fetchone()
            return row["count"] if row else 0
        except sqlite3.Error:
            # If count fails, return 0
            return 0

    def execute_table_select(
        self,
        table_name: str,
        page_number: int = 1,
        page_size: int = 50,
        where_clause: str | None = None,
        order_by: str | None = None,
    ) -> QueryResult:
        """Execute a SELECT query for a specific table.

        Args:
            table_name: Name of the table
            page_number: Page number (1-indexed)
            page_size: Number of rows per page
            where_clause: Optional WHERE clause (without 'WHERE')
            order_by: Optional ORDER BY clause (without 'ORDER BY')

        Returns:
            QueryResult object
        """
        query = f"SELECT * FROM [{table_name}]"

        if where_clause:
            query += f" WHERE {where_clause}"

        if order_by:
            query += f" ORDER BY {order_by}"

        return self.execute(query, None, page_number, page_size)

    def insert_row(self, table_name: str, values: dict[str, Any]) -> QueryResult:
        """Insert a row into a table.

        Args:
            table_name: Name of the table
            values: Dictionary of column names to values

        Returns:
            QueryResult object
        """
        columns = ", ".join(f"[{col}]" for col in values.keys())
        placeholders = ", ".join("?" for _ in values)
        query = f"INSERT INTO [{table_name}] ({columns}) VALUES ({placeholders})"

        return self.execute(query, tuple(values.values()))

    def update_row(
        self,
        table_name: str,
        values: dict[str, Any],
        where_clause: str,
        where_params: tuple[Any, ...],
    ) -> QueryResult:
        """Update rows in a table.

        Args:
            table_name: Name of the table
            values: Dictionary of column names to new values
            where_clause: WHERE clause (without 'WHERE')
            where_params: Parameters for WHERE clause

        Returns:
            QueryResult object
        """
        set_clause = ", ".join(f"[{col}] = ?" for col in values.keys())
        query = f"UPDATE [{table_name}] SET {set_clause} WHERE {where_clause}"

        params = tuple(values.values()) + where_params
        return self.execute(query, params)

    def delete_row(
        self,
        table_name: str,
        where_clause: str,
        where_params: tuple[Any, ...],
    ) -> QueryResult:
        """Delete rows from a table.

        Args:
            table_name: Name of the table
            where_clause: WHERE clause (without 'WHERE')
            where_params: Parameters for WHERE clause

        Returns:
            QueryResult object
        """
        query = f"DELETE FROM [{table_name}] WHERE {where_clause}"
        return self.execute(query, where_params)

    def validate_query(self, query: str) -> tuple[bool, str | None]:
        """Validate a SQL query without executing it.

        Args:
            query: SQL query string

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Use EXPLAIN to validate without executing
            cursor = self.connection.execute(f"EXPLAIN {query}")
            cursor.fetchall()
            return True, None
        except sqlite3.Error as e:
            return False, str(e)
