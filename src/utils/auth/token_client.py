"""
OAuth2 Token Client

This module provides functions for direct interaction with an OAuth2 token endpoint.
It handles exchanging authorization codes and refresh tokens for new access tokens.
"""

from src.utils.auth.http_client import HttpClient
from src.utils.custom_types import OAuth2Config

# Constants
DEFAULT_TOKEN_EXPIRY_SECONDS = 3600


def get_auth_token(
    config: OAuth2Config,
    code: str,
    redirect_uri: str,
) -> tuple[str | None, str | None, float]:
    """
    Exchange an authorization code for an access token and refresh token.

    Args:
        config (OAuth2Config): OAuth2 configuration containing token_url,
            client_id, client_secret, and timeout.
        code (str): The authorization code.
        redirect_uri (str): The redirect URI.
    Returns:
        Tuple[Optional[str], Optional[str], float]: (access_token,
        refresh_token, expires_in)
    Raises:
        requests.HTTPError: If the request fails.
    """
    payload = {
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri + "?",
        "client_id": config.client_id,
        "client_secret": config.client_secret,
    }

    response = HttpClient().post(
        config.token_url, data=payload, timeout=config.timeout, allow_redirects=False
    )
    response.raise_for_status()

    token_data = response.json()
    access_token = token_data.get("access_token")
    refresh_token = token_data.get("refresh_token")
    expires_in = token_data.get("expires_in", DEFAULT_TOKEN_EXPIRY_SECONDS)
    return access_token, refresh_token, expires_in


def refresh_access_token(
    config: OAuth2Config,
    refresh_token: str,
) -> tuple[str | None, str | None, float]:
    """
    Exchange a refresh token for a new access token and refresh token.
    Args:
        config (OAuth2Config): OAuth2 configuration containing token_url,
            client_id, client_secret, and timeout.
        refresh_token (str): The refresh token.
    Returns:
        Tuple[Optional[str], Optional[str], float]: (access_token,
        refresh_token, expires_in)
    Raises:
        requests.HTTPError: If the request fails.
    """
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": config.client_id,
        "client_secret": config.client_secret,
    }
    response = HttpClient().post(
        config.token_url, data=payload, timeout=config.timeout, allow_redirects=False
    )

    response.raise_for_status()
    token_data = response.json()
    access_token = token_data.get("access_token")
    new_refresh_token = token_data.get("refresh_token", refresh_token)
    expires_in = token_data.get("expires_in", DEFAULT_TOKEN_EXPIRY_SECONDS)
    return access_token, new_refresh_token, expires_in
