"""
oracle_service.py

Coordinates the retrieval and cleaning of Oracle Forum threads
using SerpAPI and Playwright, while exposing an OracleService class
for multi-source resource pipelines.
"""

from app.services.scraper import (
    find_oracle_forum_url, 
    scrape_oracle_thread_playwright,
    search_oracle_forums,
    scrape_oracle_thread
)
from app.services.cleaning import clean_oracle_scrape_result


# =====================================================
# Standalone Async Function (Used by POST /oracle/error)
# =====================================================

async def get_oracle_error_thread(error_code: str) -> dict | None:
    """
    Takes an error code, finds the forum URL via SerpAPI, scrapes it asynchronously 
    using Playwright, and cleans the unstructured text into a parsed format.
    """
    url = find_oracle_forum_url(error_code)
    
    if not url:
        return None

    scrape_data = await scrape_oracle_thread_playwright(url)
    raw_text = "\n".join(scrape_data.get("posts", []))
    
    structured_data = clean_oracle_scrape_result(raw_text)

    return {
        "url": scrape_data["url"],
        "title": scrape_data["title"],
        "question": structured_data["question"],
        "replies": structured_data["replies"]
    }


# =====================================================
# Class Wrapper (Used by resources_service.py)
# =====================================================

class OracleService:
    """
    Wrapper class to support existing imports in resources_service.py.
    Provides methods to fetch and structure Oracle forum discussions.
    """

    @staticmethod
    async def get_error_thread(error_code: str) -> dict | None:
        """Async wrapper for the specific error lookup endpoint."""
        return await get_oracle_error_thread(error_code)

    @staticmethod
    def get_discussions(query: str) -> list[dict]:
        """
        Synchronous search & scrape helper for general keyword searches
        (e.g., when called during /resources or /search/direct execution).
        """
        urls = search_oracle_forums(query)
        discussions = []

        for url in urls:
            data = scrape_oracle_thread(url)
            if data and data.get("question_body"):
                discussions.append({
                    "title": data.get("title", "Oracle Discussion"),
                    "url": url,
                    "question_body": data.get("question_body", ""),
                    "replies": data.get("replies", []),
                    "semantic_score": 0.0
                })

        return discussions