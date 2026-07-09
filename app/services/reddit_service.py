"""
reddit_service.py

Retrieves the top Reddit discussions related to
the selected Wikipedia article and user context
using Google Search (SerpAPI).
"""

import os
import requests

SERPAPI_KEY = os.getenv("SERPAPI_API_KEY")


def search_reddit(search_query: str):
    """
    Search Google for Reddit discussions.

    Example search:
        site:reddit.com Python list comprehension

    Returns:
        [
            {
                "title": "...",
                "url": "...",
                "preview": "..."
            }
        ]
    """

    google_query = f"site:reddit.com {search_query}"

    params = {
        "engine": "google",
        "q": google_query,
        "api_key": SERPAPI_KEY,
        "num": 5
    }

    try:

        response = requests.get(
            "https://serpapi.com/search",
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

    except Exception as e:

        print("\n========================")
        print("REDDIT SEARCH FAILED")
        print("========================")
        print(e)
        print("========================\n")

        return []

    reddit_results = []

    for result in data.get("organic_results", []):

        url = result.get("link", "")

        # Keep only Reddit discussions
        if "reddit.com" not in url.lower():
            continue

        reddit_results.append({

            "title": result.get("title", ""),

            "url": url,

            "preview": result.get("snippet", "")

        })

    print("\n========================")
    print("REDDIT SEARCH")
    print("========================")
    print(f"Posts Found: {len(reddit_results)}")
    print("========================")

    for item in reddit_results:
        print(item)

    print()

    return reddit_results[:5]  # Return top 5 results