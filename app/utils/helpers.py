"""
helpers.py

Contains small reusable helper functions used
throughout the project.
"""
import re
def normalize_query(query: str) -> str:
    """
    Normalizes the user's search query.

    Example:
        "   Java   Programming   "

    becomes

        "Java Programming"
    """
    query = query.strip()
    query = re.sub(r"\s+", " ", query)
    return query


def contains_only_special_characters(query: str) -> bool:
    """
    Returns True if the query contains
    only symbols.

    Example

    "@@@@"

    "$%^&"

    "!!!"
    """
    return re.fullmatch(r"[^a-zA-Z0-9]+", query) is not None