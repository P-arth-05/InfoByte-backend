"""
search_service.py

Responsible only for searching Wikipedia
and resolving search cache hits.
"""

import time

from app.utils.query_utils import build_query

from app.services.scraper import search_wikipedia

from app.db.database import (
    get_search_cache,
    get_cached_article,
    log_search
)


# =====================================================
# Search
# =====================================================

def search(query: str):
    """
    Search workflow.

    Responsibilities

    1. Normalize query
    2. Search Cache lookup
    3. Article Cache lookup
    4. Wikipedia Search
    5. Return candidate articles

    Scraping is handled by article_service.py.
    """

    start_time = time.perf_counter()

    # =====================================================
    # STEP 1
    # Normalize Query
    # =====================================================

    normalized_query = build_query(query, "")

    # =====================================================
    # STEP 2
    # Search Cache Lookup
    # =====================================================

    search_cache = get_search_cache(normalized_query)

    if search_cache is not None:

        print("\n========================")
        print("SEARCH CACHE HIT")
        print("========================\n")

        pageid = search_cache["pageid"]

        # =================================================
        # STEP 3
        # Article Cache Lookup
        # =================================================

        cached_article = get_cached_article(pageid)

        if cached_article is not None:

            print("\n========================")
            print("ARTICLE CACHE HIT")
            print("========================\n")

            response_time_ms = int(
                (time.perf_counter() - start_time) * 1000
            )

            log_search(
                keyword=normalized_query,
                source="cache",
                response_time_ms=response_time_ms
            )

            return {

                "query": normalized_query,

                "status": "success",

                "title": cached_article["title"],

                "pageid": cached_article["pageid"],

                "url": cached_article["url"],

                "summary": cached_article["summary"],

                "headings": cached_article["headings"]

            }

        print("\n========================")
        print("SEARCH CACHE HIT")
        print("ARTICLE CACHE MISS")
        print("========================\n")

    else:

        print("\n========================")
        print("SEARCH CACHE MISS")
        print("========================\n")

    # =====================================================
    # STEP 4
    # Wikipedia Search
    # =====================================================

    search_results = search_wikipedia(normalized_query)

    response_time_ms = int(
        (time.perf_counter() - start_time) * 1000
    )

    log_search(
        keyword=normalized_query,
        source="wikipedia",
        response_time_ms=response_time_ms
    )

    # =====================================================
    # STEP 5
    # No Results
    # =====================================================

    if not search_results:

        return {

            "query": normalized_query,

            "status": "not_found",

            "message": "No matching Wikipedia articles found."

        }

    # =====================================================
    # STEP 6
    # Return Candidate Articles
    # =====================================================

    print("\n========================")
    print("Wikipedia returned")
    print(len(search_results), "results")
    print("========================\n")

    for article in search_results:
        print(article)

    return {

        "query": normalized_query,

        "status": "multiple_results",

        "options": search_results

    }