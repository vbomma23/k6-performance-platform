import time
from typing import Any

import requests

from src.utils.auth.form_parser import FormParser
from src.utils.auth.http_client import HttpClient
from src.utils.auth.token_client import OAuth2Config, get_auth_token, refresh_access_token
from src.utils.auth.token_provider import TokenProvider
from src.utils.auth.url_parser import extract_code_from_url, resolve_form_action
from src.utils.custom_types import EnvData, OAuth2Token, UserCredentials
from src.utils.logger import LoggerFactory

# Constants
TOKEN_MASK_LENGTH = 8
USER_AGENT = "DRC-Perf-Test/1.0"


class OAuth2Client(TokenProvider):
    """
    Handles the OAuth2 authentication flow, including login, form parsing, and token retrieval.

    Use case:
    This class is used to automate OAuth2 authentication for performance testing scenarios, such as:
    - Simulating user login and token retrieval in Locust load tests
    - Validating authentication flows under load
    - Refreshing tokens automatically during long-running tests
    - Supporting multiple environments and user credentials
    """

    def __init__(
        self,
        user_credentials: UserCredentials,
        environment_info: EnvData,
        form_parser_cls: type[FormParser] | None = None,
        expiry_buffer: int = 60,
        http_client: HttpClient | None = None,
    ) -> None:
        """
        Initializes the OAuth2Client with credentials and an optional form parser class.
        :param user_credentials: UserCredentials instance with USERNAME, PASSWORD,
            CLIENT_ID, CLIENT_SECRET
        :param environment_info: EnvData instance with environment configuration
        :param form_parser_cls: Optional form parser class
        :param expiry_buffer: Seconds before expiry to refresh the token.
        :param http_client: Optional HTTP client for dependency injection
        """
        self.user_credentials = user_credentials
        self.env_data = environment_info
        self.client = http_client or HttpClient()
        self.form_parser_cls = form_parser_cls if form_parser_cls is not None else FormParser
        self.cached_token: OAuth2Token | None = None
        self.token_expiry: float | None = None
        self.expiry_buffer = expiry_buffer  # seconds before expiry to refresh
        self.logger = LoggerFactory.get_logger(self.__class__.__name__)
        self._oauth_config = self._create_oauth_config()

    def _create_oauth_config(self) -> OAuth2Config:
        """Create a reusable OAuth2 config from credentials and env data."""
        return OAuth2Config(
            token_url=self.env_data.TOKEN_URL,
            client_id=self.user_credentials.CLIENT_ID,
            client_secret=self.user_credentials.CLIENT_SECRET,
        )

    def get_authorization_code(self) -> str:
        """
        Orchestrates the OAuth2 authorization code flow.
        Returns:
            str: Authorization code.
        """
        login_url = self._get_authorization_url()
        logged_in = self._login(login_url)
        code, continuation_response = self._handle_intermediate_form(logged_in, login_url)
        return code or self._handle_authorization_form(continuation_response)

    def _get_authorization_url(self) -> str:
        params = {
            "response_type": "code",
            "client_id": self.user_credentials.CLIENT_ID,
            "client_secret": self.user_credentials.CLIENT_SECRET,
            "redirect_uri": self.env_data.REDIRECT_URI,
        }
        if getattr(self.env_data, "STATE", None):
            params["state"] = self.env_data.STATE
        auth_response = self.client.get(self.env_data.AUTH_URL, params=params, allow_redirects=True)
        auth_response.raise_for_status()
        return auth_response.url

    def _login(self, login_url: str) -> Any:
        login_data = {
            "username": self.user_credentials.USERNAME,
            "password": self.user_credentials.PASSWORD,
        }
        csrf_token = self.form_parser_cls.__call__(
            self.client.get(login_url).content
        ).get_csrf_token()
        if csrf_token:
            login_data["csrfmiddlewaretoken"] = csrf_token
        headers = {
            "User-Agent": USER_AGENT,
            "Referer": login_url,
            "Content-Type": "application/x-www-form-urlencoded",
        }
        return self.client.post(login_url, data=login_data, headers=headers, allow_redirects=False)

    def _handle_intermediate_form(self, logged_in: Any, login_url: str) -> tuple[str | None, Any]:
        form_parser = self.form_parser_cls.__call__(logged_in.text)
        form_action = form_parser.get_action(login_url)
        continuation_data = {
            "csrfmiddlewaretoken": form_parser.get_csrf_token() or "",
            "username": self.user_credentials.USERNAME,
            "password": self.user_credentials.PASSWORD,
            "next": form_parser.get_field_value("next") or "",
            "login_button_pressed": "Log In",
        }
        form_action_url = resolve_form_action(form_action, login_url)
        continuation_response = self.client.post(
            form_action_url,
            data=continuation_data,
            headers={
                "User-Agent": USER_AGENT,
                "Referer": logged_in.url,
                "Content-Type": "application/x-www-form-urlencoded",
            },
            allow_redirects=True,
        )
        code = extract_code_from_url(continuation_response.url)
        return (code, None) if code else (None, continuation_response)

    def _handle_authorization_form(self, continuation_response: Any) -> str:
        auth_form_parser = self.form_parser_cls.__call__(continuation_response.text)
        auth_action = auth_form_parser.get_action(continuation_response.url)
        auth_action_url = resolve_form_action(auth_action, continuation_response.url)
        auth_data = {"allow": "Authorize"}
        auth_data.update(auth_form_parser.get_hidden_fields())
        headers = {
            "User-Agent": USER_AGENT,
            "Referer": continuation_response.url,
            "Content-Type": "application/x-www-form-urlencoded",
        }
        auth_response = self.client.post(
            auth_action_url,
            data=auth_data,
            headers=headers,
            allow_redirects=True,
        )
        code = extract_code_from_url(auth_response.url)

        if not code:
            msg = f"Authorization code not found in response URL: {auth_response.url}"
            raise ValueError(msg)

        return code

    def get_token(self) -> OAuth2Token:
        """
        Retrieve access and refresh tokens using the authorization code or
        refresh token if available and not expired.
        Returns:
            OAuth2Token: Structured token object.
        """
        now = time.time()
        # Check if we have a cached token and it is still valid then return it
        if self.cached_token and self.token_expiry and now < self.token_expiry - self.expiry_buffer:
            return self.cached_token

        # Try to refresh the token if refresh_token is available
        if self.cached_token and self.cached_token.refresh_token:
            masked_token = (
                f"{self.cached_token.refresh_token[:TOKEN_MASK_LENGTH]}..."
                if len(self.cached_token.refresh_token) > TOKEN_MASK_LENGTH
                else "***"
            )
            self.logger.info("Refreshing token: %s", masked_token)
            try:
                # Attempt to refresh the access token using the refresh token
                self.logger.info("Using refresh token: %s", masked_token)
                access_token, refresh_token, expires_in = refresh_access_token(
                    config=self._oauth_config,
                    refresh_token=self.cached_token.refresh_token,
                )
                self.cached_token = OAuth2Token(
                    access_token=access_token, refresh_token=refresh_token
                )
                self.token_expiry = now + expires_in
            except (requests.RequestException, ValueError, KeyError):
                self.logger.exception("Token refresh failed")
                # If refresh fails, fall back to full flow
            else:
                # This block is executed if the refresh was successful without exceptions
                return self.cached_token

        # if we don't have valid token and refresh token got expired then need to get a new token
        self.logger.info("Getting new token for user: %s", self.user_credentials.USERNAME)
        code = self.get_authorization_code()
        access_token, refresh_token, expires_in = get_auth_token(
            config=self._oauth_config,
            code=code,
            redirect_uri=self.env_data.REDIRECT_URI,
        )
        self.cached_token = OAuth2Token(access_token=access_token, refresh_token=refresh_token)
        self.token_expiry = now + expires_in
        return self.cached_token


if __name__ == "__main__":
    # Example usage
    from src.config.settings import settings

    # Use the first user from the list of credentials
    oauth_client = OAuth2Client(settings.user_credentials[0], settings.env_data)
    token = oauth_client.get_token()
    logger = LoggerFactory.get_logger("main")
    print(f"Access Token: {token.access_token}")
    print(f"Refresh Token: {token.refresh_token}")
