"""
Environment Configuration Management

This module handles environment-specific configurations for different testing environments.
"""

from enum import Enum
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Constants
DEFAULT_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


class EnvironmentType(Enum):
    """Supported environment types"""

    STAGING = "staging"
    PRODUCTION = "production"
    PERFORMANCE = "performance"


class Environment:
    """Environment configuration manager"""

    def __init__(self, env_type: EnvironmentType = None):
        self.env_type = env_type or self._detect_environment()
        self._config = self._load_environment_config()

    @staticmethod
    def _detect_environment() -> EnvironmentType:
        """Auto-detect environment from environment variables"""
        env_name = os.getenv("ENVIRONMENT", "staging").lower()
        try:
            return EnvironmentType(env_name)
        except ValueError:
            return EnvironmentType.STAGING

    def _load_environment_config(self) -> dict[str, Any]:
        """Load environment-specific configuration"""
        base_config = {
            "auth": {
                "auth_url": os.getenv("AUTH_URL", "https://app.staging.drchrono.com/o/authorize/"),
                "token_url": os.getenv("TOKEN_URL", "https://app.staging.drchrono.com/o/token/"),
                "redirect_uri": os.getenv("REDIRECT_URI", "https://staging.drchrono.com/"),
                "state": os.getenv("STATE"),
            },
            "api": {
                "host": os.getenv("HOST", "https://app.staging.drchrono.com"),
                "timeout": int(os.getenv("API_TIMEOUT", "30")),
                "retry_count": int(os.getenv("API_RETRY_COUNT", "3")),
                "rate_limit": int(os.getenv("API_RATE_LIMIT", "100")),
            },
            "performance": {
                "sla_threshold_ms": int(os.getenv("SLA_THRESHOLD_MS", "2000")),
                "default_users": int(os.getenv("DEFAULT_USERS", "15")),
                "default_rampup": int(os.getenv("DEFAULT_RAMPUP", "6")),
                "default_runtime": os.getenv("DEFAULT_RUNTIME", "5m"),
            },
            "database": {
                "host": os.getenv("PGHOST", "localhost"),
                "port": int(os.getenv("PGPORT", "5432")),
                "user": os.getenv("PGUSER", "postgres"),
                "password": os.getenv("PGPASSWORD", "password"),
                "database": os.getenv("PGDATABASE", "postgres"),
            },
            "logging": {
                "level": os.getenv("LOG_LEVEL", "INFO"),
                "format": os.getenv("LOG_FORMAT", DEFAULT_LOG_FORMAT),
            },
            "paths": {
                "data_dir": Path("data"),
                "logs_dir": Path("logs"),
                "reports_dir": Path("reports"),
                "users_file": Path("data/users.json"),
            },
        }

        # Environment-specific overrides
        env_overrides = self._get_environment_overrides()
        return self._merge_configs(base_config, env_overrides)

    def _get_environment_overrides(self) -> dict[str, Any]:
        """Get environment-specific configuration overrides"""
        overrides = {
            EnvironmentType.PRODUCTION: {
                "api": {
                    "host": "https://app.drchrono.com",
                    "timeout": 60,
                    "retry_count": 5,
                },
                "auth": {
                    "auth_url": "https://app.drchrono.com/o/authorize/",
                    "token_url": "https://app.drchrono.com/o/token/",
                    "redirect_uri": "https://drchrono.com/",
                },
                "performance": {
                    "sla_threshold_ms": 1000,
                },
                "logging": {
                    "level": "WARNING",
                },
            },
            EnvironmentType.STAGING: {
                "api": {
                    "timeout": 45,
                    "retry_count": 3,
                    "rate_limit": 200,
                },
                "performance": {
                    "sla_threshold_ms": 1500,
                    "default_users": 25,
                    "default_rampup": 8,
                    "default_runtime": "10m",
                },
                "logging": {
                    "level": "INFO",
                },
            },
        }

        # Add new performance environment
        if not hasattr(EnvironmentType, "PERFORMANCE"):
            overrides[EnvironmentType.PERFORMANCE] = {
                "api": {
                    "timeout": 60,
                    "retry_count": 5,
                    "rate_limit": 500,
                },
                "performance": {
                    "sla_threshold_ms": 1000,
                    "default_users": 50,
                    "default_rampup": 15,
                    "default_runtime": "15m",
                },
                "logging": {
                    "level": "WARNING",
                },
            }

        return overrides.get(self.env_type, {})

    def _merge_configs(self, base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
        """Recursively merge configuration dictionaries"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key_path: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'api.host')"""
        keys = key_path.split(".")
        value = self._config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def get_section(self, section: str) -> dict[str, Any]:
        """Get entire configuration section"""
        return self._config.get(section, {})

    @property
    def auth_config(self) -> dict[str, Any]:
        """Get authentication configuration"""
        return self.get_section("auth")

    @property
    def api_config(self) -> dict[str, Any]:
        """Get API configuration"""
        return self.get_section("api")

    @property
    def performance_config(self) -> dict[str, Any]:
        """Get performance testing configuration"""
        return self.get_section("performance")

    @property
    def database_config(self) -> dict[str, Any]:
        """Get database configuration"""
        return self.get_section("database")

    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.env_type == EnvironmentType.PRODUCTION

    @property
    def is_staging(self) -> bool:
        """Check if running in staging environment"""
        return self.env_type == EnvironmentType.STAGING
