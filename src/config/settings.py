"""
Settings Management Module

Central settings management for the DrChrono Performance Testing Framework.
Provides singleton access to configuration and validation.
"""

import json
from pathlib import Path
from typing import Any, Optional

from src.utils.custom_types import EnvData, UserCredentials
from src.utils.logger import LoggerFactory

from .environments import Environment

logger = LoggerFactory.get_logger(__name__)

# Constants for validation
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


class Settings:
    """Singleton settings manager for centralized configuration"""

    _instance: Optional["Settings"] = None
    _initialized = False

    def __new__(cls) -> "Settings":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.environment = Environment()
            self._user_credentials: list[UserCredentials] | None = None
            self._env_data: EnvData | None = None
            self._initialized = True

    @property
    def env_data(self) -> EnvData:
        """Get environment data for OAuth2 authentication"""
        if self._env_data is None:
            auth_config = self.environment.auth_config
            self._env_data = EnvData(
                AUTH_URL=auth_config["auth_url"],
                TOKEN_URL=auth_config["token_url"],
                REDIRECT_URI=auth_config["redirect_uri"],
                STATE=auth_config["state"],
            )
        return self._env_data

    @property
    def user_credentials(self) -> list[UserCredentials]:
        """Get user credentials with lazy loading"""
        if self._user_credentials is None:
            self._user_credentials = self._load_user_credentials()
        return self._user_credentials

    def _load_user_credentials(self) -> list[UserCredentials]:
        """Load user credentials from JSON file"""
        users_file = self.environment.get("paths.users_file")

        # Ensure absolute path relative to project root
        if not users_file.is_absolute():
            # Assuming settings.py is in src/config/, project root is two levels up
            project_root = Path(__file__).parent.parent.parent
            users_file = project_root / users_file

        if not users_file.exists():
            print(f"Users file not found: {users_file}")
            logger.error("Users file not found: %s", users_file)
            return []

        try:
            with users_file.open() as f:
                users_data = json.load(f)

            credentials = [
                UserCredentials(
                    USERNAME=creds["USERNAME"],
                    PASSWORD=creds["PASSWORD"],
                    CLIENT_ID=creds["CLIENT_ID"],
                    CLIENT_SECRET=creds["CLIENT_SECRET"],
                )
                for creds in users_data
            ]

            logger.info("Loaded %d user credentials", len(credentials))
            return credentials

        except (json.JSONDecodeError, KeyError):
            logger.exception("Error loading user credentials")
            return []

    def get_api_config(self) -> dict[str, Any]:
        """Get API configuration"""
        return self.environment.api_config

    def get_performance_config(self) -> dict[str, Any]:
        """Get performance testing configuration"""
        return self.environment.performance_config

    def get_database_config(self) -> dict[str, Any]:
        """Get database configuration"""
        return self.environment.database_config

    def get_host(self) -> str:
        """Get the API host URL"""
        return self.environment.get("api.host")

    def get_sla_threshold(self) -> int:
        """Get SLA threshold in milliseconds"""
        return self.environment.get("performance.sla_threshold_ms")

    def get_default_users(self) -> int:
        """Get default number of users for load testing"""
        return self.environment.get("performance.default_users")

    def get_data_directory(self) -> Path:
        """Get the data directory path"""
        return self.environment.get("paths.data_dir")

    def get_logs_directory(self) -> Path:
        """Get the logs directory path"""
        return self.environment.get("paths.logs_dir")

    def is_production_environment(self) -> bool:
        """Check if running in production environment"""
        return self.environment.is_production

    def validate_configuration(self) -> dict[str, Any]:
        """Validate current configuration and return validation results"""
        issues = []

        # Validate user credentials
        if not self.user_credentials:
            issues.append("No user credentials found")

        # Validate required directories
        data_dir = self.get_data_directory()
        if not data_dir.exists():
            issues.append(f"Data directory does not exist: {data_dir}")

        logs_dir = self.get_logs_directory()
        if not logs_dir.exists():
            try:
                logs_dir.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created logs directory: {logs_dir}")
            except Exception as e:
                issues.append(f"Cannot create logs directory: {e}")

        # Validate API configuration
        host = self.get_host()
        if not host:
            issues.append("API host is not configured")

        # Validate SLA threshold
        sla_threshold = self.get_sla_threshold()
        if sla_threshold <= 0:
            issues.append("SLA threshold must be positive")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "total_issues": len(issues),
            "environment": self.environment.env_type.value,
            "host": host,
            "users_count": len(self.user_credentials),
        }


# Global settings instance
settings = Settings()
