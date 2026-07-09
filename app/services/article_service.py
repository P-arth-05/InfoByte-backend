"""
article_service.py

Responsible for retrieving the Wikipedia article
selected by the user.

Workflow

User selects article
        ↓
Article Cache Lookup
        ↓
Cache Hit?
        ↓
Return Article

Cache Miss?
        ↓
Download HTML
        ↓
Parse HTML
        ↓
Clean Article
        ↓
(Continues in Part 2)
"""

import time

from app.db.database import (
    get_cached_article,
    save_article_to_cache,
    save_search_cache,
    log_search
)

from app.services.scraper import download_article
from app.services.parser import parse_article
from app.services.cleaning import clean_article
from app.services.summarizer import generate_ai_summary
from app.services.wordcloud_service import generate_wordcloud

import time



# =====================================================
# Get Article
# =====================================================

def get_article(
    normalized_query: str,
    pageid: int,
    title: str,
    url: str
):
    """
    Retrieve the Wikipedia article selected by the user.

    Parameters
    ----------
    normalized_query : str
        Normalized search query entered by the user.

    pageid : int
        Wikipedia Page ID.

    title : str
        Title selected by the user.

    url : str
        Wikipedia article URL.
    """

    start_time = time.perf_counter()

    # =====================================================
    # STEP 1
    # Article Cache Lookup
    # =====================================================

    cached_article = get_cached_article(pageid)

    if cached_article is not None:

        print("\n========================")
        print("ARTICLE CACHE HIT")
        print("========================\n")

        # -----------------------------------------------
        # IMPORTANT
        # -----------------------------------------------
        # Even though the article already exists,
        # this query may be new.
        #
        # Therefore update search_cache as well.
        # -----------------------------------------------

        save_search_cache(
            normalized_query,
            pageid
        )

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

            "headings": cached_article["headings"],

            "sections": cached_article["sections"],

            "word_cloud": cached_article["word_cloud"]
        }

    print("\n========================")
    print("ARTICLE CACHE MISS")
    print("========================\n")

    # =====================================================
    # STEP 2
    # Download HTML
    # =====================================================

    step_start = time.perf_counter()
    html = download_article(url)
    print(
        f"Download HTML: {time.perf_counter() - step_start:.2f} seconds"
    )

    print("\n========================")
    print("HTML Successfully Downloaded")
    print("Length:", len(html))
    print("========================\n")

    # =====================================================
    # STEP 3
    # Parse HTML
    # =====================================================

    step_start = time.perf_counter()
    parsed_article = parse_article(html)
    print(
        f"Parse Article: {time.perf_counter() - step_start:.2f} seconds"
    )

   

    print("\n========================")
    print("Article Parsed Successfully")
    print("========================\n")

    # =====================================================
    # STEP 4
    # Clean Article
    # =====================================================

    step_start = time.perf_counter()
    cleaned_article = clean_article(parsed_article)
    print(
        f"Clean Article: {time.perf_counter() - step_start:.2f} seconds"
    )

    

    print("\n========================")
    print("Article Cleaned Successfully")
    print("========================\n")

    # =====================================================
    # STEP 5
    # Generate AI Summary
   # =====================================================

    print("\n========================")
    print("GENERATING AI SUMMARY")
    print("========================")

    step_start = time.perf_counter()

    ai_summary = generate_ai_summary(
        cleaned_article["full_text"]
   )

    print(
    f"AI Summary: {time.perf_counter() - step_start:.2f} seconds"
    )

    summary = {
       "wikipedia": cleaned_article["summary"],
        "ai": ai_summary
   }
    print("\n========================")
    print("AI SUMMARY GENERATED")
    print("========================\n")
    # =====================================================
    # STEP 6
    # Generate Word Cloud
    # =====================================================

    print("\n========================")
    print("GENERATING WORD CLOUD")
    print("========================")

    step_start = time.perf_counter()

    word_cloud = generate_wordcloud(
        cleaned_article["full_text"]
    )

    print(
        f"Word Cloud: {time.perf_counter() - step_start:.2f} seconds"
    )

    print("\n========================")
    print("WORD CLOUD GENERATED")
    print("========================\n")

    # =====================================================
    # Continue in Part 2
    # =====================================================

    # =====================================================
    # STEP 5
    # Build Cache Object
    # =====================================================

    article_to_cache = {

    "query": normalized_query,

    "title": cleaned_article["title"],

    "pageid": pageid,

    "url": url,

    "summary": summary,

    "headings": cleaned_article["headings"],

    "sections": cleaned_article["sections"],

    "word_cloud": word_cloud

    }

    # =====================================================
    # STEP 6
    # Save Article Cache
    # =====================================================

    
    step_start = time.perf_counter()

    save_article_to_cache(article_to_cache)

    print(
        f"Save Cache: {time.perf_counter() - step_start:.2f} seconds"
    )

    
    print("\n========================")
    print("ARTICLE SAVED TO CACHE")
    print("========================\n")

    # =====================================================
    # STEP 7
    # Save Search Cache
    # =====================================================

    step_start = time.perf_counter()
    save_search_cache(
        normalized_query,
        pageid
    )

    print(
        f"Update Search Cache: {time.perf_counter() - step_start:.2f} seconds"
    )


    print("\n========================")
    print("SEARCH CACHE UPDATED")
    print("========================\n")

    # =====================================================
    # STEP 8
    # Log Search
    # =====================================================

    response_time_ms = int(
        (time.perf_counter() - start_time) * 1000
    )

    log_search(
        keyword=normalized_query,
        source="wikipedia",
        response_time_ms=response_time_ms
    )

    # =====================================================
    # STEP 9
    # Return Response
    # =====================================================

    print("\n========================")
    print("TOTAL ARTICLE PIPELINE")
    print("========================")
    print(
        f"Total Time: {time.perf_counter() - start_time:.2f} seconds"
    )
    print("========================\n")

    return {

    "query": normalized_query,

    "status": "success",

    "title": cleaned_article["title"],

    "pageid": pageid,

    "url": url,

    "summary": summary,

    "headings": cleaned_article["headings"],

    "sections": cleaned_article["sections"],


    "word_cloud": word_cloud

    }