"""
Performance testing utilities for OAuth2 authentication.

This module provides utilities specifically designed for performance testing scenarios,
including token pre-warming and metrics collection.
"""

import time

from src.utils.auth.http_client import HttpClient
from src.utils.auth.oauth2 import OAuth2Client
from src.utils.custom_types import EnvData, OAuth2Token, UserCredentials
from src.utils.logger import LoggerFactory


class OAuth2PerformanceHelper:
    """Helper class for OAuth2 performance testing operations."""

    def __init__(self, env_data: EnvData):
        self.env_data = env_data
        self.logger = LoggerFactory.get_logger(self.__class__.__name__)

    def warm_up_tokens(self, user_list: list[UserCredentials]) -> dict[str, OAuth2Token]:
        """
        Pre-authenticate users before performance test starts.

        Args:
            user_list: List of user credentials to pre-authenticate

        Returns:
            dict: Mapping of usernames to their OAuth2 tokens
        """
        tokens = {}
        self.logger.info("Starting token warm-up for %d users", len(user_list))

        start_time = time.time()
        for i, user in enumerate(user_list, 1):
            user_start = time.time()
            try:
                client = OAuth2Client(user, self.env_data)
                tokens[user.USERNAME] = client.get_token()
                user_duration = time.time() - user_start
                self.logger.info(
                    "User %d/%d authenticated in %.2fs: %s",
                    i,
                    len(user_list),
                    user_duration,
                    user.USERNAME,
                )
            except (ValueError, ConnectionError, TimeoutError):
                self.logger.exception("Failed to authenticate user %s", user.USERNAME)

        total_duration = time.time() - start_time
        success_count = len(tokens)
        self.logger.info(
            "Token warm-up completed: %d/%d users in %.2fs (avg: %.2fs per user)",
            success_count,
            len(user_list),
            total_duration,
            total_duration / len(user_list) if user_list else 0,
        )

        return tokens

    def create_authenticated_client(self, user_credentials: UserCredentials) -> OAuth2Client:
        """
        Create an OAuth2Client with performance optimizations enabled.

        Args:
            user_credentials: User credentials for authentication

        Returns:
            OAuth2Client: Configured OAuth2 client
        """
        # Create HTTP client with logging enabled for performance monitoring
        http_client = HttpClient(enable_logging=True)

        return OAuth2Client(
            user_credentials=user_credentials,
            env_data=self.env_data,
            http_client=http_client,
        )


class TokenMetricsCollector:
    """Collects metrics for token operations during performance testing."""

    def __init__(self):
        self.logger = LoggerFactory.get_logger(self.__class__.__name__)
        self.metrics = {
            "token_acquisitions": 0,
            "token_refreshes": 0,
            "total_auth_time": 0.0,
            "auth_failures": 0,
        }

    def track_token_operation(self, operation_type: str, duration: float, *, success: bool):
        """
        Track a token operation for metrics collection.

        Args:
            operation_type: Type of operation ('acquire' or 'refresh')
            duration: Time taken for the operation
            success: Whether the operation was successful
        """
        if operation_type == "acquire":
            self.metrics["token_acquisitions"] += 1
        elif operation_type == "refresh":
            self.metrics["token_refreshes"] += 1

        if success:
            self.metrics["total_auth_time"] += duration
        else:
            self.metrics["auth_failures"] += 1

        self.logger.info(
            "Token %s %s in %.2fs",
            operation_type,
            "succeeded" if success else "failed",
            duration,
        )

    def get_metrics_summary(self) -> dict:
        """Get a summary of collected metrics."""
        token_acquisitions = self.metrics["token_acquisitions"]
        token_refreshes = self.metrics["token_refreshes"]
        total_operations = token_acquisitions + token_refreshes
        avg_auth_time = (
            self.metrics["total_auth_time"] / total_operations if total_operations > 0 else 0
        )

        success_rate = (
            (total_operations - self.metrics["auth_failures"]) / total_operations * 100
            if total_operations > 0
            else 0
        )

        return {
            **self.metrics,
            "total_operations": total_operations,
            "average_auth_time": avg_auth_time,
            "success_rate": success_rate,
        }

    def log_summary(self):
        """Log a summary of collected metrics."""
        summary = self.get_metrics_summary()
        self.logger.info(
            "Auth Metrics Summary - Operations: %d, Avg Time: %.2fs, Success Rate: %.1f%%",
            summary["total_operations"],
            summary["average_auth_time"],
            summary["success_rate"],
        )
