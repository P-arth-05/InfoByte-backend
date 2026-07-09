"""
Database helper functions for InfoByte.

Responsible for:
1. Connecting to Supabase PostgreSQL
2. Managing Search Cache
3. Managing Article Cache
4. Logging searches
"""

import os
import json
from datetime import datetime

import psycopg2
from dotenv import load_dotenv

from app.utils.query_utils import build_query
from psycopg2.extras import Json

load_dotenv()


# --------------------------------------------------------
# PostgreSQL Connection
# --------------------------------------------------------

connection = psycopg2.connect(
    host=os.getenv("SUPABASE_DB_HOST"),
    port=os.getenv("SUPABASE_DB_PORT"),
    database=os.getenv("SUPABASE_DB_NAME"),
    user=os.getenv("SUPABASE_DB_USER"),
    password=os.getenv("SUPABASE_DB_PASSWORD")
)

connection.autocommit = True

print("✅ Connected to Supabase PostgreSQL")


# ========================================================
# SEARCH CACHE
# ========================================================

def get_search_cache(query: str):
    """
    Returns the cached mapping

    normalized_query
            ↓
         pageid
    """

    normalized_query = build_query(query)

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            pageid
        FROM search_cache
        WHERE normalized_query = %s
        LIMIT 1
        """,
        (normalized_query,)
    )

    row = cursor.fetchone()

    cursor.close()

    if row is None:
        return None

    return {
        "pageid": row[0]
    }


def save_search_cache(
    query: str,
    pageid: int
):
    """
    Stores

    normalized_query
            ↓
         pageid
    """

    normalized_query = build_query(query)

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO search_cache
        (
            normalized_query,
            pageid
        )

        VALUES
        (
            %s,
            %s
        )

        ON CONFLICT(normalized_query)

        DO UPDATE SET

            pageid = EXCLUDED.pageid,
            updated_at = CURRENT_TIMESTAMP
        """,
        (
            normalized_query,
            pageid
        )
    )

    cursor.close()


# ========================================================
# ARTICLE CACHE
# ========================================================

def get_cached_article(pageid: int):
    """
    Fetch a cached article using
    Wikipedia pageid.
    """

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
        query,
        title,
        pageid,
        url,
        summary,
        headings,
        sections,
        word_cloud
        FROM cache
        WHERE pageid = %s
        LIMIT 1
     """,
     (pageid,)
   )
    row = cursor.fetchone()

    cursor.close()

    if row is None:
        return None

    # ----------------------------------------------------
    # Deserialize JSON fields
    # ----------------------------------------------------

   # ----------------------------------------------------
    # Deserialize JSON fields only if needed
    # ----------------------------------------------------

    summary = row[4]

    if isinstance(summary, str):
        summary = json.loads(summary)

    headings = row[5]

    if isinstance(headings, str):
        headings = json.loads(headings)
    
    sections = row[6]

    if isinstance(sections, str):
        sections = json.loads(sections)

    # ----------------------------------------------------
    # Backward compatibility
    #
    # Older cache entries stored summary as a list.
    # Convert them into the new structure.
    # ----------------------------------------------------

    if isinstance(summary, list):

        summary = {

            "wikipedia": summary,

            "ai": ""

        }

    return {

    "query": row[0],

    "title": row[1],

    "pageid": row[2],

    "url": row[3],

    "summary": summary,

    "headings": headings,

    "sections": sections,

    "word_cloud": row[7]

}

# ========================================================
# SAVE ARTICLE TO CACHE
# ========================================================

def save_article_to_cache(article: dict):
    """
    Save the scraped Wikipedia article.

    The cache is uniquely identified by pageid.
    """

    normalized_query = build_query(article["query"])

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO cache
        (
        query,
        title,
        pageid,
        url,
        summary,
        headings,
        sections,
        word_cloud
        )

        VALUES
        (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            %s
        )

        ON CONFLICT(pageid)

        DO UPDATE SET

            query = EXCLUDED.query,
            title = EXCLUDED.title,
            url = EXCLUDED.url,
            summary = EXCLUDED.summary,
            headings = EXCLUDED.headings,
            sections = EXCLUDED.sections,
            word_cloud = EXCLUDED.word_cloud,
            updated_at = CURRENT_TIMESTAMP
        """,
        
        (
                normalized_query,
                article["title"],
                article["pageid"],
                article["url"],
                Json(article["summary"]),
                Json(article["headings"]),
                Json(article["sections"]),
                article["word_cloud"]
        )
        
    )

    cursor.close()


# ========================================================
# SEARCH LOG
# ========================================================

def log_search(
    keyword: str,
    source: str,
    response_time_ms: int
):
    """
    Log every search request.
    """

    normalized_keyword = build_query(keyword)

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO search_log
        (
            keyword,
            searched_at,
            source,
            response_time_ms
        )

        VALUES
        (
            %s,
            %s,
            %s,
            %s
        )
        """,
        (
            normalized_keyword,
            datetime.now(),
            source,
            response_time_ms
        )
    )

    cursor.close()