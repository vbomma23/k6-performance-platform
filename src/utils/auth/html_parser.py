from __future__ import annotations

from typing import Any

from bs4 import BeautifulSoup
from bs4.element import Tag


class HTMLParser:
    """
    HTMLParser wraps BeautifulSoup to provide a clean, object-oriented interface for
    HTML element search and attribute extraction.
    """

    def __init__(self, html: str | bytes, parser: str = "html.parser") -> None:
        """
        Initialize the HTMLParser with HTML content.
        Args:
            html (str | bytes): The HTML content to parse.
            parser (str): The parser to use (default: 'html.parser').
        """
        self._soup = BeautifulSoup(html, parser)

    def find(self, tag: str, attrs: dict[str, Any] | None = None) -> HTMLParser:
        """
        Find a single element and return a new HTMLParser instance for further
        searching.
        Args:
            tag (str): The tag name to search for.
            attrs (dict, optional): Attributes to match.
        Returns:
            HTMLParser: Parser for the found element.
        Raises:
            ValueError: If the element is not found.
        """
        attrs = attrs or {}
        element = self._soup.find(tag, attrs=attrs)
        if isinstance(element, Tag):
            return HTMLParser._from_tag(element)
        msg = f"Element '{tag}' with attributes {attrs} not found in html"
        raise ValueError(msg)

    def find_all(
        self, tag: str, attrs: dict[str, Any] | None = None, **kwargs: Any
    ) -> list[HTMLParser]:
        """
        Find all matching elements and return a list of HTMLParser instances.
        Args:
            tag (str): The tag name to search for.
            attrs (dict, optional): Attributes to match.
            **kwargs: Additional attributes to match.
        Returns:
            List[HTMLParser]: List of parsers for each found element.
        """
        attrs = attrs or {}
        if kwargs:
            attrs.update(kwargs)
        elements = self._soup.find_all(tag, attrs=attrs)
        return [HTMLParser._from_tag(e) for e in elements if isinstance(e, Tag)]

    def get_attr(self, name: str) -> str | None:
        """
        Get the value of a specific attribute from the current element.
        Args:
            name (str): Attribute name.
        Returns:
            Optional[str]: Attribute value or None.
        Raises:
            ValueError: If attribute retrieval is not supported.
        """
        if hasattr(self._soup, "get"):
            value = self._soup.get(name)
            return str(value) if value is not None else None
        msg = "Current element doesn't support attribute retrieval"
        raise ValueError(msg)

    def text(self, *, strip: bool = True) -> str:
        """
        Get the text content of the current element.
        Args:
            strip (bool): Whether to strip whitespace (default: True).
        Returns:
            str: Text content.
        """
        return self._soup.get_text(strip=strip)

    def value(
        self,
        tag: str | None = None,
        attrs: dict[str, Any] | None = None,
        default: str | None = None,
    ) -> str:
        """
        Get the 'value' attribute of an element. If tag is provided, find that
        element first.
        Args:
            tag (str, optional): Tag to search for.
            attrs (dict, optional): Attributes to match.
            default (str, optional): Default value if not found.
        Returns:
            str: Value attribute.
        Raises:
            ValueError: If value is not found and no default is provided.
        """
        attrs = attrs or {}
        if tag:
            element = self.find(tag, attrs)
            val = element.get_attr("value")
        else:
            val = self.get_attr("value")
        if val is not None:
            return val
        if default is not None:
            return default
        target = f"element: {tag}" if tag else "current element"
        msg = f"Value attribute not found for {target}"
        raise ValueError(msg)

    def has_attr(self, name: str) -> bool:
        """
        Check if the current element has a specific attribute.
        Args:
            name (str): Attribute name.
        Returns:
            bool: True if attribute exists, False otherwise.
        """
        return hasattr(self._soup, "has_attr") and self._soup.has_attr(name)

    def tag(self) -> str:
        """
        Get the tag name of the current element.
        Returns:
            str: Tag name.
        Raises:
            ValueError: If tag name is not available.
        """
        if hasattr(self._soup, "name"):
            return self._soup.name
        msg = "Current element doesn't have a tag name"
        raise ValueError(msg)

    def form_action(self, attrs: dict[str, Any] | None = None) -> str:
        """
        Get the action attribute of a form element.
        Args:
            attrs (dict, optional): Attributes to match the form.
        Returns:
            str: Action attribute value.
        Raises:
            ValueError: If action attribute is not found.
        """
        attrs = attrs or {}
        form_element = self.find("form", attrs)
        action = form_element.get_attr("action")
        if action is not None:
            return action
        msg = f"Action attribute not found for form with attributes {attrs}"
        raise ValueError(msg)

    @classmethod
    def _from_tag(cls, tag: Tag) -> HTMLParser:
        """
        Create an HTMLParser instance from a BeautifulSoup Tag.
        Args:
            tag (Tag): BeautifulSoup Tag object.
        Returns:
            HTMLParser: Instance wrapping the tag.
        """
        instance = cls.__new__(cls)
        instance._soup = tag  # noqa: SLF001
        return instance
