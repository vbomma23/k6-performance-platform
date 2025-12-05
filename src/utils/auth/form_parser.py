from src.utils.auth.html_parser import HTMLParser


class FormParser:
    """
    FormParser extracts form-related data from HTML using HTMLParser.
    Follows SRP and is easily testable.
    """

    def __init__(self, html: str | bytes) -> None:
        """
        Initialize with HTML content.
        Args:
            html (str | bytes): HTML content to parse.
        """
        self.parser = HTMLParser(html)

    def get_csrf_token(self) -> str:
        """
        Extract CSRF token from form input.
        Returns:
            str: CSRF token value.
        """
        return self.parser.value("input", {"name": "csrfmiddlewaretoken"})

    def get_hidden_fields(self) -> dict[str, str]:
        """
        Extract all hidden input fields from the form.
        Returns:
            dict: Mapping of field names to values.
        """
        fields = {}
        for hidden_input in self.parser.find_all("input", attrs={"type": "hidden"}):
            name = hidden_input.get_attr("name")
            value = hidden_input.get_attr("value")
            if name and value:
                fields[name] = value
        return fields

    def get_action(self, default_url: str) -> str:
        """
        Get the action attribute of the form, or fallback to default_url.
        Args:
            default_url (str): Fallback URL if action is not found.
        Returns:
            str: Action URL.
        """
        return self.parser.get_attr("action") or default_url

    def get_field_value(self, name: str) -> str:
        """
        Get the value of a specific input field by name.
        Args:
            name (str): Field name.
        Returns:
            str: Field value or None.
        """
        return self.parser.value("input", {"name": name}, default=None)
