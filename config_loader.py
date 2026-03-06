"""Configuration loader for the alert bot."""
import yaml
import os
from typing import Dict, Any


class Config:
    """Configuration manager for the alert bot."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize configuration loader.

        Args:
            config_path: Path to the configuration file
        """
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file.

        Returns:
            Configuration dictionary
        """
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}. "
                f"Please copy config.yaml.example to config.yaml and configure it."
            )

        with open(self.config_path, 'r') as file:
            return yaml.safe_load(file)

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key.

        Args:
            key: Configuration key (supports dot notation, e.g., 'notifications.telegram.enabled')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_alert_rules(self):
        """Get all enabled alert rules.

        Returns:
            List of enabled alert rules
        """
        rules = self.config.get('alert_rules', [])
        return [rule for rule in rules if rule.get('enabled', False)]

    def get_notification_channels(self):
        """Get all enabled notification channels.

        Returns:
            Dictionary of enabled notification channels
        """
        notifications = self.config.get('notifications', {})
        return {
            channel: config
            for channel, config in notifications.items()
            if config.get('enabled', False)
        }
