"""
validators.py

Business validation for InfoByte.

Pydantic already validates

• string type
• minimum length
• maximum length

This file performs additional
application-specific validation.
"""

import re
from fastapi import HTTPException
from app.utils.helpers import (
    normalize_query,
    contains_only_special_characters
)
HTML_PATTERN = re.compile(
    r"<[^>]+>"
)
SQL_PATTERN = re.compile(
    r"(select|insert|update|delete|drop|alter|truncate|union|--)",
    re.IGNORECASE
)

def validate_query(query: str) -> str:
    """
    Validates the search query.

    Returns
    -------
    Normalized query
    """
    query = normalize_query(query)
    if not query:
        raise HTTPException(
        status_code=400,
        detail="Query cannot be empty or contain only whitespace."
    )
    if contains_only_special_characters(query):

        raise HTTPException(
            status_code=400,
            detail="Query contains only special characters."

        )

    if HTML_PATTERN.search(query):
        raise HTTPException(
            status_code=400,
            detail="HTML tags are not allowed."

        )

    if SQL_PATTERN.search(query):
        raise HTTPException(
            status_code=400,
            detail="Invalid search query."

        )

    return query
