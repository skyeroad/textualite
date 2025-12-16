"""Settings management for Textualite."""

import json
from typing import Any

from textualite.config import CONFIG_DIR, THEME_DARK


class Settings:
    """Manages application settings persistence."""

    def __init__(self) -> None:
        """Initialize settings manager."""
        self.config_dir = CONFIG_DIR
        self.settings_file = self.config_dir / "settings.json"
        self._settings: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load settings from file."""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r') as f:
                    self._settings = json.load(f)
            else:
                # Create default settings
                self._settings = {
                    "theme": THEME_DARK,
                }
        except Exception:
            # If there's any error loading, use defaults
            self._settings = {
                "theme": THEME_DARK,
            }

    def _save(self) -> None:
        """Save settings to file."""
        try:
            # Create config directory if it doesn't exist
            self.config_dir.mkdir(parents=True, exist_ok=True)

            with open(self.settings_file, 'w') as f:
                json.dump(self._settings, f, indent=2)
        except Exception:
            # Silently fail if we can't save settings
            pass

    def get_theme(self) -> str:
        """Get the saved theme preference.

        Returns:
            Theme name (e.g., "textual-dark" or "textual-light")
        """
        return self._settings.get("theme", THEME_DARK)

    def set_theme(self, theme: str) -> None:
        """Save theme preference.

        Args:
            theme: Theme name to save
        """
        self._settings["theme"] = theme
        self._save()

    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value.

        Args:
            key: Setting key
            default: Default value if key doesn't exist

        Returns:
            Setting value or default
        """
        return self._settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a setting value.

        Args:
            key: Setting key
            value: Value to save
        """
        self._settings[key] = value
        self._save()
