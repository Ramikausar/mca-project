import json
import os
from pathlib import Path
from core.logger import logger

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"
CONFIG_DIR.mkdir(exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "theme": "Dark",
    "db_path": str(BASE_DIR / "database" / "securescan.db"),
    "export_path": str(BASE_DIR / "exports"),
    "nmap_path": "nmap",    # Default assumes it is in system PATH or will be configured
    "default_scan_type": "Quick Scan",
    "auto_save": True,
    "logging_level": "DEBUG",
    "notifications_enabled": True,
    "backup_path": str(BASE_DIR / "backups")
}

class AppConfig:
    def __init__(self):
        self.settings = DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        """Loads configuration settings from the JSON file."""
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Merge keys to support updates
                    for k, v in data.items():
                        self.settings[k] = v
                logger.info("Configuration settings loaded successfully.")
            except Exception as e:
                logger.error(f"Error loading configuration: {e}. Falling back to default settings.")
                self.settings = DEFAULT_SETTINGS.copy()
        else:
            logger.info("No configuration file found. Using default settings.")
            self.save()

    def save(self):
        """Saves current settings to the JSON file."""
        try:
            # Ensure directories exist
            Path(self.settings["db_path"]).parent.mkdir(parents=True, exist_ok=True)
            Path(self.settings["export_path"]).mkdir(parents=True, exist_ok=True)
            Path(self.settings["backup_path"]).mkdir(parents=True, exist_ok=True)

            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
            logger.info("Configuration settings saved successfully.")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration settings: {e}")
            return False

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        if self.settings.get("auto_save", True):
            self.save()

    def reset_to_defaults(self):
        """Resets configurations to their defaults."""
        self.settings = DEFAULT_SETTINGS.copy()
        self.save()
        logger.info("Configuration settings reset to defaults.")

# Global instance of configurations
config = AppConfig()
