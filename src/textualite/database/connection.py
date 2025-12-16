"""Database connection management for SQLite."""

import sqlite3
from pathlib import Path
from typing import Any


class DatabaseConnection:
    """Manages SQLite database connections with context manager support."""

    def __init__(self, db_path: Path | str) -> None:
        """Initialize database connection.

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = Path(db_path)
        self.connection: sqlite3.Connection | None = None
        self._is_open = False

    def connect(self) -> sqlite3.Connection:
        """Open connection to the database.

        Returns:
            SQLite connection object

        Raises:
            sqlite3.Error: If connection fails
            FileNotFoundError: If database file doesn't exist
        """
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database file not found: {self.db_path}")

        try:
            self.connection = sqlite3.connect(
                str(self.db_path),
                check_same_thread=False,  # Allow use across threads
                timeout=10.0,  # 10 second timeout
            )
            # Enable foreign key constraints
            self.connection.execute("PRAGMA foreign_keys = ON")
            # Set row factory to return dict-like rows
            self.connection.row_factory = sqlite3.Row
            self._is_open = True
            return self.connection
        except sqlite3.Error as e:
            raise sqlite3.Error(f"Failed to connect to database: {e}") from e

    def close(self) -> None:
        """Close the database connection."""
        if self.connection:
            try:
                self.connection.close()
            except sqlite3.Error:
                pass  # Ignore errors on close
            finally:
                self.connection = None
                self._is_open = False

    def execute(self, query: str, parameters: tuple[Any, ...] | None = None) -> sqlite3.Cursor:
        """Execute a SQL query.

        Args:
            query: SQL query string
            parameters: Optional query parameters

        Returns:
            SQLite cursor object

        Raises:
            sqlite3.Error: If query execution fails
            RuntimeError: If connection is not open
        """
        if not self.is_open:
            raise RuntimeError("Database connection is not open")

        try:
            if parameters:
                return self.connection.execute(query, parameters)
            return self.connection.execute(query)
        except sqlite3.Error as e:
            raise sqlite3.Error(f"Query execution failed: {e}") from e

    def executemany(self, query: str, parameters: list[tuple[Any, ...]]) -> sqlite3.Cursor:
        """Execute a SQL query with multiple parameter sets.

        Args:
            query: SQL query string
            parameters: List of parameter tuples

        Returns:
            SQLite cursor object

        Raises:
            sqlite3.Error: If query execution fails
            RuntimeError: If connection is not open
        """
        if not self.is_open:
            raise RuntimeError("Database connection is not open")

        try:
            return self.connection.executemany(query, parameters)
        except sqlite3.Error as e:
            raise sqlite3.Error(f"Query execution failed: {e}") from e

    def commit(self) -> None:
        """Commit the current transaction."""
        if self.connection:
            self.connection.commit()

    def rollback(self) -> None:
        """Rollback the current transaction."""
        if self.connection:
            self.connection.rollback()

    @property
    def is_open(self) -> bool:
        """Check if connection is open."""
        return self._is_open and self.connection is not None

    @property
    def database_name(self) -> str:
        """Get the database file name."""
        return self.db_path.name

    def __enter__(self) -> "DatabaseConnection":
        """Context manager entry."""
        if not self.is_open:
            self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        self.close()

    def __del__(self) -> None:
        """Destructor to ensure connection is closed."""
        self.close()

    def __repr__(self) -> str:
        """Return string representation."""
        status = "open" if self.is_open else "closed"
        return f"DatabaseConnection('{self.db_path}', {status})"
