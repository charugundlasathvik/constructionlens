"""File processing and system I/O utilities.
"""
import os


def get_file_extension(filename: str) -> str:
    """Returns the lowercased extension of a filename without the dot."""
    _, ext = os.path.splitext(filename)
    return ext.lstrip(".").lower()
