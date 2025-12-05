"""
Configurable and Performance-Optimized HTTP Client

This module provides a unified HTTP client optimized for performance testing.
Key features include:
- Automatic token injection for authenticated requests.
- Configurable connection pooling.
- Configurable retry strategy with backoff.
- Optional logging for debugging.

Configuration can be managed via environment variables:
- HTTP_MAX_RETRIES: The total number of retries to attempt.
- HTTP_POOL_CONNECTIONS: The number of connection pools to cache.
- HTTP_POOL_MAXSIZE: The maximum number of connections to save in the pool.
"""

import os
from typing import Any

import requests
from requests import Response
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.utils.logger import LoggerFactory

from .token_provider import TokenProvider

# Constants for connection pooling
DEFAULT_POOL_CONNECTIONS = 100
DEFAULT_POOL_MAXSIZE = 100
DEFAULT_MAX_RETRIES = 3


class HttpClient:
    """
    Unified HTTP client that manages tokens if a TokenProvider is given,
    otherwise acts as a plain session. Dynamically injects the latest
    access token before each request.

    Optimized for performance testing with connection pooling and retry logic.
    """

    def __init__(
        self,
        token_provider: TokenProvider | None = None,
        session: requests.Session | None = None,
        *,
        enable_logging: bool = False,
    ):
        self.token_provider = token_provider
        self.session = session or self._create_optimized_session()
        self.logger = LoggerFactory.get_logger(self.__class__.__name__) if enable_logging else None

    def _create_optimized_session(self) -> requests.Session:
        """Create a session optimized for performance testing."""
        session = requests.Session()

        # Get configurable values from environment variables or use defaults
        max_retries = int(os.getenv("HTTP_MAX_RETRIES", DEFAULT_MAX_RETRIES))
        pool_connections = int(os.getenv("HTTP_POOL_CONNECTIONS", DEFAULT_POOL_CONNECTIONS))
        pool_maxsize = int(os.getenv("HTTP_POOL_MAXSIZE", DEFAULT_POOL_MAXSIZE))

        # Configure retry strategy
        retry_strategy = Retry(
            total=max_retries,
            status_forcelist=[429, 500, 502, 503, 504],
            backoff_factor=1,
        )

        # Configure HTTP adapter with connection pooling
        adapter = HTTPAdapter(
            pool_connections=pool_connections,
            pool_maxsize=pool_maxsize,
            max_retries=retry_strategy,
        )

        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _prepare_headers(self, headers: dict[str, str] | None = None) -> dict:
        headers = headers.copy() if headers else {}
        if self.token_provider:
            token = self.token_provider.get_token().access_token
            headers["Authorization"] = f"Bearer {token}"
        return headers

    def _request(self, method: str, url: str, **kwargs: Any) -> Response:
        kwargs["headers"] = self._prepare_headers(kwargs.get("headers"))

        if self.logger:
            self.logger.debug("Making %s request to %s", method, url)

        response = self.session.request(method, url, **kwargs)

        if self.logger:
            self.logger.debug("Response: %s %s", response.status_code, response.reason)

        return response

    def get(self, url: str, **kwargs: Any) -> Response:
        return self._request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> Response:
        return self._request("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> Response:
        return self._request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> Response:
        return self._request("DELETE", url, **kwargs)

    def patch(self, url: str, **kwargs: Any) -> Response:
        return self._request("PATCH", url, **kwargs)
