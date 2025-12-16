"""Entry point for Textualite SQLite client."""

import argparse
import sys
from pathlib import Path

from textualite.app import TextualiteSQLiteApp
from textualite.config import APP_NAME, APP_VERSION, APP_DESCRIPTION


def main() -> None:
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(
        prog="textualite",
        description=APP_DESCRIPTION,
        epilog="For more information, visit: https://github.com/yourusername/textualite"
    )

    parser.add_argument(
        "database",
        nargs="?",
        type=Path,
        help="SQLite database file to open (optional)"
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"{APP_NAME} {APP_VERSION}"
    )

    parser.add_argument(
        "--theme",
        choices=["dark", "light"],
        default="dark",
        help="Color theme (default: dark)"
    )

    args = parser.parse_args()

    # Validate database file if provided
    if args.database:
        if not args.database.exists():
            print(f"Error: Database file not found: {args.database}", file=sys.stderr)
            sys.exit(1)

        if not args.database.is_file():
            print(f"Error: Path is not a file: {args.database}", file=sys.stderr)
            sys.exit(1)

    # Create and run application
    app = TextualiteSQLiteApp(database_path=args.database)

    # Set initial theme
    if args.theme == "light":
        app.theme = "textual-light"
    else:
        app.theme = "textual-dark"

    # Run the app
    app.run()


if __name__ == "__main__":
    main()
