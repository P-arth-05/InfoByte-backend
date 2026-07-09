# =====================================================
# Query Utilities
# =====================================================

import re


# =====================================================
# Clean Individual Text
# =====================================================

def clean_text(text: str) -> str:
    """
    Cleans a Wikipedia article title or user context
    before building search queries.
    """

    if not text:
        return ""

    # Remove Wikipedia disambiguation
    # Example:
    # Python (programming language) -> Python
    text = re.sub(r"\s*\([^)]*\)", "", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =====================================================
# Remove Duplicate Words
# =====================================================

def remove_duplicates(article_title: str, context: str = "") -> str:
    """
    Removes duplicate words while preserving order.
    Duplicate comparison is case-insensitive.
    """

    result = []
    seen = set()

    combined = f"{article_title} {context}".strip()

    for word in combined.split():

        key = word.lower()

        if key not in seen:
            seen.add(key)
            result.append(word)

    return " ".join(result)


# =====================================================
# Build Search Query
# =====================================================

def build_query(article_title: str, context: str = "") -> str:
    """
    Builds the final search query.

    Works for both:

    1. Search endpoint
       build_query("Python")

    2. Resources endpoint
       build_query("Python", "list comprehension")
    """

    article_title = clean_text(article_title)
    context = clean_text(context)

    query = remove_duplicates(article_title, context)
    query = re.sub(r"\s+", " ", query).strip()

    print("\n========================")
    print("QUERY BUILDER")
    print("========================")
    print(query)
    print("========================\n")

    return query