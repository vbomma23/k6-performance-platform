"""
Token Provider Abstract Base Class

This module defines the abstract base class (ABC) for token providers.
Any class that provides OAuth2 tokens should implement this interface.
"""

from abc import ABC, abstractmethod

from src.utils.custom_types import OAuth2Token


class TokenProvider(ABC):
    @abstractmethod
    def get_token(self) -> OAuth2Token:
        """Retrieve the current OAuth2 token."""
