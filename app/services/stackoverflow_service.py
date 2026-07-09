"""
stackoverflow_service.py

Responsible for retrieving relevant Stack Overflow
discussions using the official Stack Exchange API.

Workflow

User Context
        ↓
Search Stack Overflow
        ↓
Top Relevant Questions
        ↓
Retrieve Question Bodies
        ↓
Clean HTML
        ↓
Generate Summary
        ↓
Return Results
"""

import requests

from app.services.cleaning import (
    clean_stackoverflow_body,
    generate_stackoverflow_summary,
)

# =====================================================
# Stack Exchange API
# =====================================================

SEARCH_API = "https://api.stackexchange.com/2.3/search/advanced"
QUESTION_API = "https://api.stackexchange.com/2.3/questions"

HEADERS = {
    "User-Agent": "InfoByte/1.0 (Educational Project)"
}


# =====================================================
# Search Stack Overflow
# =====================================================

def search_stackoverflow(search_query: str):
    """
    Search Stack Overflow and return the
    top relevant discussions.

    Parameters
    ----------
    search_query : str

    Returns
    -------
    list
    """

    print("\n========================")
    print("STACK OVERFLOW SEARCH")
    print("========================")
    print(search_query)
    print("========================\n")

    # ============================================
    # Search Questions
    # ============================================

    params = {
        "site": "stackoverflow",
        "q": search_query,
        "sort": "relevance",
        "order": "desc",
        "pagesize": 5,
    }

    response = requests.get(
        SEARCH_API,
        params=params,
        headers=HEADERS,
        timeout=10,
    )

    response.raise_for_status()

    search_data = response.json()
    questions = search_data.get("items", [])

    print("\n========================")
    print("QUESTIONS FOUND")
    print("========================")
    print(len(questions))
    print("========================\n")

    if not questions:
        return []

    # ============================================
    # Collect Question IDs
    # ============================================

    question_ids = [str(question["question_id"]) for question in questions]
    ids = ";".join(question_ids)

    # ============================================
    # Fetch Question Details
    # ============================================

    body_url = f"{QUESTION_API}/{ids}"

    body_params = {
        "site": "stackoverflow",
        "filter": "withbody",
    }

    body_response = requests.get(
        body_url,
        params=body_params,
        headers=HEADERS,
        timeout=10,
    )

    body_response.raise_for_status()

    body_data = body_response.json()

    body_lookup = {}
    for item in body_data.get("items", []):
        body_lookup[item["question_id"]] = item

    print("\n========================")
    print("QUESTION DETAILS FETCHED")
    print("========================")
    print(len(body_lookup))
    print("========================\n")

    # ============================================
    # Build Final Results
    # ============================================

    results = []

    for question in questions:
        # --------------------------------------------
        # Retrieve Complete Question Information
        # --------------------------------------------

        question_data = body_lookup.get(question["question_id"], {})
        html = question_data.get("body", "")
        cleaned_body = clean_stackoverflow_body(html)
        summary = generate_stackoverflow_summary(cleaned_body)

        # --------------------------------------------
        # Additional Metadata
        # (Required for Phase 5.3B)
        # --------------------------------------------

        answer_count = question_data.get("answer_count", 0)
        view_count = question_data.get("view_count", 0)
        is_answered = question_data.get("is_answered", False)
        accepted_answer_id = question_data.get("accepted_answer_id", None)

        # --------------------------------------------
        # Build Result
        # --------------------------------------------

        result = {
            "question_id": question_data.get("question_id"),
            "title": question_data.get("title", ""),
            "url": question_data.get("link", ""),
            "summary": summary,
            "score": question_data.get("score", 0),
            "tags": question_data.get("tags", []),
            # ----------------------------------------
            # Metadata for Resource Quality Scoring
            # ----------------------------------------
            "answer_count": answer_count,
            "view_count": view_count,
            "is_answered": is_answered,
            "accepted_answer_id": accepted_answer_id,
        }

        print("\n------------------------")
        print(result["title"])
        print("------------------------")
        print("Score          :", result["score"])
        print("Views          :", result["view_count"])
        print("Answers        :", result["answer_count"])
        print("Accepted       :", result["is_answered"])
        print("Tags           :", result["tags"])
        print("------------------------\n")

        results.append(result)

    # ============================================
    # Return Results
    # ============================================

    print("\n========================")
    print("RETURNING STACK OVERFLOW RESULTS")
    print("========================")
    print("Returned:", len(results))
    print("========================\n")

    return results


# =====================================================
# Standalone Testing
# =====================================================

if __name__ == "__main__":
    query = "Python list comprehension"

    resources = search_stackoverflow(query)

    print("\n===================================")
    print("STACK OVERFLOW TEST RESULTS")
    print("===================================\n")

    for index, resource in enumerate(resources, start=1):
        print(f"Result {index}")
        print("-" * 60)

        print("Title:")
        print(resource["title"])
        print()

        print("URL:")
        print(resource["url"])
        print()

        print("Summary:")
        print(resource["summary"])
        print()

        print("Score:")
        print(resource["score"])
        print()

        print("Answer Count:")
        print(resource["answer_count"])
        print()

        print("View Count:")
        print(resource["view_count"])
        print()

        print("Accepted Answer:")
        print(resource["is_answered"])
        print()

        print("Accepted Answer ID:")
        print(resource["accepted_answer_id"])
        print()

        print("Tags:")
        print(", ".join(resource["tags"]))

        print("\n" + "=" * 60 + "\n")