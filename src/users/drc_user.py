"""
Base User Class for DrChrono EHR

This module defines the base user class, `DRCUsers`, for all simulated users
in the DrChrono EHR performance tests. It handles user initialization,
authentication, and credential management with improved token management.
"""

import itertools
import time

from locust import HttpUser

from src.config.settings import settings
from src.utils.auth.oauth2 import OAuth2Client
from src.utils.logger import LoggerFactory

logger = LoggerFactory.get_logger(__name__)


# Global token pool for efficient authentication management
class TokenPool:
    """Manages a pool of authentication tokens to reduce OAuth2 calls"""

    def __init__(self):
        self._tokens = {}
        self._token_expiry = {}
        self._user_creds_iterator = None

    def get_token(self, user_id: str) -> str | None:
        """Get a valid token for the user, refresh if needed"""
        current_time = time.time()

        # Check if token exists and is not expired
        if (
            user_id in self._tokens
            and user_id in self._token_expiry
            and self._token_expiry[user_id] > current_time + 300
        ):  # 5 min buffer
            return self._tokens[user_id]

        # Need to get/refresh token
        return self._refresh_token(user_id)

    def _refresh_token(self, user_id: str) -> str | None:
        """Refresh token for a specific user"""
        try:
            if self._user_creds_iterator is None:
                user_creds = settings.user_credentials
                if not user_creds:
                    logger.error("No user credentials available")
                    return None
                self._user_creds_iterator = itertools.cycle(user_creds)

            user_credentials = next(self._user_creds_iterator)
            oauth_client = OAuth2Client(user_credentials, settings.env_data)
            token_response = oauth_client.get_token()

            if token_response and token_response.access_token:
                self._tokens[user_id] = token_response.access_token
                # Assume token expires in 1 hour if not specified
                expires_in = getattr(token_response, "expires_in", 3600)
                self._token_expiry[user_id] = time.time() + expires_in

                logger.info(f"Successfully refreshed token for user {user_id}")
                return token_response.access_token
            logger.error(f"Failed to get token for user {user_id}")
            return None

        except Exception as e:
            logger.error(f"Error refreshing token for user {user_id}: {e}")
            return None


# Global token pool instance
token_pool = TokenPool()


class DRCUsers(HttpUser):
    """
    Base class for all DrChrono users with improved authentication and configuration management.

    This class handles the common setup for all user types, including:
    - Efficient token management with pooling and refresh capabilities
    - Centralized configuration management
    - Enhanced error handling and logging
    - Performance monitoring integration
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.oauth_client = None
        self.token = None
        self.user_id = f"user_{id(self)}"  # Unique user identifier

        # Set host from centralized configuration
        if not hasattr(self.__class__, "_host_set"):
            self.__class__.host = settings.get_host()
            self.__class__._host_set = True

    def on_start(self) -> None:
        """Initialize user session with token authentication"""
        try:
            # Get token from pool (more efficient than OAuth2 per user)
            self.token = token_pool.get_token(self.user_id)

            if not self.token:
                logger.error(f"Failed to obtain token for user {self.user_id}")
                return

            # Set up HTTP client headers
            self.client.headers.update(
                {
                    "Authorization": f"Bearer {self.token}",
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "User-Agent": f"DrChrono-PerformanceTest/{self.user_id}",
                }
            )

            logger.info(f"User {self.user_id} authenticated successfully")

        except Exception as e:
            logger.error(f"Error during user {self.user_id} initialization: {e}")
            raise

    def on_stop(self) -> None:
        """Clean up when user session ends"""
        logger.info(f"User {self.user_id} session ended")

    def refresh_token_if_needed(self) -> bool:
        """Refresh token if it's expired or about to expire"""
        try:
            new_token = token_pool.get_token(self.user_id)
            if new_token and new_token != self.token:
                self.token = new_token
                self.client.headers["Authorization"] = f"Bearer {self.token}"
                logger.info(f"Token refreshed for user {self.user_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error refreshing token for user {self.user_id}: {e}")
            return False
