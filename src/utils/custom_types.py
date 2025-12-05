from dataclasses import dataclass

DEFAULT_TIMEOUT_SECONDS = 10


@dataclass(frozen=True)
class EnvData:
    AUTH_URL: str
    TOKEN_URL: str
    REDIRECT_URI: str
    STATE: str | None = None


@dataclass(frozen=True)
class UserCredentials:
    USERNAME: str
    PASSWORD: str
    CLIENT_ID: str
    CLIENT_SECRET: str


@dataclass
class OAuth2Config:
    """Configuration for OAuth2 token operations."""

    token_url: str
    client_id: str
    client_secret: str
    timeout: int = DEFAULT_TIMEOUT_SECONDS


@dataclass
class OAuth2Token:
    access_token: str
    refresh_token: str
