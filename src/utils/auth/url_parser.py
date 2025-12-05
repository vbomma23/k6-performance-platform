"""
URL Parsing Utilities

This module provides utility functions for parsing and manipulating URLs,
specifically for handling OAuth2 redirects and form actions.
"""

import re
from urllib.parse import parse_qs, urljoin, urlparse


def resolve_form_action(form_action: str, base_url: str) -> str:
    """
    Resolve a form action URL relative to a base URL.
    Args:
        form_action (str): The form's action attribute.
        base_url (str): The base URL to resolve against.
    Returns:
        str: The resolved absolute URL.
    """
    if not form_action or form_action == ".":
        return base_url
    if form_action.startswith("/"):
        match = re.match(r"(https?://[^/]+)", base_url)
        return match.group(1) + form_action if match else base_url
    if not form_action.startswith("http"):
        return urljoin(base_url, form_action)
    return form_action


def extract_code_from_url(url: str) -> str:
    """
    Extract the authorization code from a URL's query parameters.
    Args:
        url (str): The URL containing the code.
    Returns:
        str: The extracted code.
    Raises:
        ValueError: If no code is found in the URL.
    """
    parsed = urlparse(url)
    code = parse_qs(parsed.query).get("code")
    if code and code[0]:
        return code[0]
    msg = "No code found in URL"
    raise ValueError(msg)
