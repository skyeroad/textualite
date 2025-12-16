"""File picker widget for selecting SQLite database files."""

from pathlib import Path
from textual.message import Message
from textual_fspicker import FileOpen

from textualite.config import DB_EXTENSIONS


class DatabaseSelected(Message):
    """Message posted when a database file is selected."""

    def __init__(self, file_path: Path) -> None:
        """Initialize message.

        Args:
            file_path: Path to the selected database file
        """
        self.file_path = file_path
        super().__init__()


# FilePickerDialog is just an alias for FileOpen
# We use it directly with push_screen_wait in the app
FilePickerDialog = FileOpen
