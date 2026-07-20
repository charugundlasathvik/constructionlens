"""Text manipulation and parsing helpers.
"""


def clean_line_breaks(text: str) -> str:
    """Replaces carriage returns and standardizes line endings to LF."""
    return text.replace("\r\n", "\n").replace("\r", "\n")
