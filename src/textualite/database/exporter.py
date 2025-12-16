"""Data export functionality for CSV and JSON formats."""

import csv
import json
from pathlib import Path
from typing import Any

from textualite.database.query_executor import QueryResult


class DataExporter:
    """Exports query results to various formats."""

    @staticmethod
    def export_to_csv(result: QueryResult, file_path: Path | str) -> tuple[bool, str | None]:
        """Export query results to CSV file.

        Args:
            result: QueryResult object with data to export
            file_path: Path to output CSV file

        Returns:
            Tuple of (success, error_message)
        """
        try:
            file_path = Path(file_path)

            with file_path.open("w", newline="", encoding="utf-8") as csvfile:
                if not result.rows:
                    # Write headers only if no rows
                    writer = csv.writer(csvfile)
                    writer.writerow(result.column_names)
                    return True, None

                # Write data
                writer = csv.DictWriter(csvfile, fieldnames=result.column_names)
                writer.writeheader()

                for row in result.rows:
                    # Convert None to empty string for CSV
                    cleaned_row = {
                        key: "" if value is None else value
                        for key, value in row.items()
                    }
                    writer.writerow(cleaned_row)

            return True, None

        except IOError as e:
            return False, f"Failed to write CSV file: {e}"
        except Exception as e:
            return False, f"Unexpected error during CSV export: {e}"

    @staticmethod
    def export_to_json(
        result: QueryResult,
        file_path: Path | str,
        indent: int = 2,
    ) -> tuple[bool, str | None]:
        """Export query results to JSON file.

        Args:
            result: QueryResult object with data to export
            file_path: Path to output JSON file
            indent: JSON indentation level (default: 2)

        Returns:
            Tuple of (success, error_message)
        """
        try:
            file_path = Path(file_path)

            # Prepare data structure
            data = {
                "columns": result.column_names,
                "row_count": result.row_count,
                "rows": result.rows,
            }

            with file_path.open("w", encoding="utf-8") as jsonfile:
                json.dump(data, jsonfile, indent=indent, ensure_ascii=False, default=str)

            return True, None

        except IOError as e:
            return False, f"Failed to write JSON file: {e}"
        except Exception as e:
            return False, f"Unexpected error during JSON export: {e}"

    @staticmethod
    def export_to_json_lines(
        result: QueryResult,
        file_path: Path | str,
    ) -> tuple[bool, str | None]:
        """Export query results to JSON Lines format (one JSON object per line).

        Args:
            result: QueryResult object with data to export
            file_path: Path to output JSON Lines file

        Returns:
            Tuple of (success, error_message)
        """
        try:
            file_path = Path(file_path)

            with file_path.open("w", encoding="utf-8") as jsonfile:
                for row in result.rows:
                    json.dump(row, jsonfile, ensure_ascii=False, default=str)
                    jsonfile.write("\n")

            return True, None

        except IOError as e:
            return False, f"Failed to write JSON Lines file: {e}"
        except Exception as e:
            return False, f"Unexpected error during JSON Lines export: {e}"

    @staticmethod
    def get_suggested_filename(query: str, format: str) -> str:
        """Generate a suggested filename based on query and format.

        Args:
            query: SQL query string
            format: Export format ('csv' or 'json')

        Returns:
            Suggested filename
        """
        # Extract table name from query if possible
        query_upper = query.upper().strip()
        table_name = "export"

        if query_upper.startswith("SELECT"):
            # Try to extract table name from "FROM table_name"
            parts = query_upper.split()
            try:
                from_index = parts.index("FROM")
                if from_index + 1 < len(parts):
                    table_name = parts[from_index + 1].strip("[];,").lower()
            except (ValueError, IndexError):
                pass

        # Create filename with timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        extension = format.lower()

        return f"{table_name}_{timestamp}.{extension}"

    @staticmethod
    def validate_export_path(file_path: Path | str) -> tuple[bool, str | None]:
        """Validate that the export path is writable.

        Args:
            file_path: Path to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            file_path = Path(file_path)

            # Check if parent directory exists
            if not file_path.parent.exists():
                return False, f"Directory does not exist: {file_path.parent}"

            # Check if parent is writable
            if not file_path.parent.is_dir():
                return False, f"Parent path is not a directory: {file_path.parent}"

            # Check if file exists and is writable
            if file_path.exists():
                if not file_path.is_file():
                    return False, f"Path exists but is not a file: {file_path}"
                if not file_path.parent.stat().st_mode & 0o200:
                    return False, f"File is not writable: {file_path}"

            return True, None

        except Exception as e:
            return False, f"Path validation error: {e}"
