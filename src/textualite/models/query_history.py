"""Data models for query history."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class QueryRecord:
    """A record of a query execution."""

    query: str
    timestamp: datetime
    execution_time: float  # in seconds
    row_count: int = 0
    success: bool = True
    error_message: str | None = None
    database_name: str | None = None

    def __str__(self) -> str:
        """Return string representation of query record."""
        status = "SUCCESS" if self.success else "ERROR"
        time_str = self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        return f"[{status}] {time_str} - {self.query[:50]}..."

    def get_short_query(self, max_length: int = 50) -> str:
        """Get truncated query string."""
        if len(self.query) <= max_length:
            return self.query
        return self.query[:max_length - 3] + "..."

    def format_execution_time(self) -> str:
        """Format execution time for display."""
        if self.execution_time < 1:
            return f"{self.execution_time * 1000:.2f}ms"
        return f"{self.execution_time:.2f}s"
