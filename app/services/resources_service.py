"""
resources_service.py

Builds a search query using

Wikipedia Article + User Context (or just direct queries)

and retrieves related discussions from

1. Stack Overflow
2. Reddit
3. Oracle Forums

Finally,

1. Semantically ranks all retrieved documents
2. Filters irrelevant results
3. Computes Resource Quality Scores for SO
"""

from app.utils.query_utils import build_query

from app.services.stackoverflow_service import (
    search_stackoverflow
)

from app.services.reddit_service import (
    search_reddit
)

from app.services.oracle_service import (
    OracleService
)

from app.services.semantic_ranker import (
    rank_documents
)

from app.services.stackoverflow_quality import (
    add_quality_scores
)


# =====================================================
# Configuration
# =====================================================

SEMANTIC_THRESHOLD = 0.50


# =====================================================
# Main Entry Points
# =====================================================

def get_resources(
    article_title: str,
    context: str
):
    """
    Retrieve resources related to a selected
    Wikipedia article.
    """
    
    # -------------------------------------------------
    # Build Search Query with Wikipedia Context
    # -------------------------------------------------
    
    search_query = build_query(

        article_title,

        context

    )
    
    print("\n========================")
    print("QUERY BUILDER (WIKIPEDIA)")
    print("========================")
    print(search_query)
    print("========================\n")
    
    return _process_resources(search_query, context)


def get_direct_resources(
    query: str
):
    """
    Bypass the Wikipedia anchor entirely.
    Directly search platforms using the raw query.
    """
    
    print("\n========================")
    print("QUERY BUILDER (DIRECT)")
    print("========================")
    print(query)
    print("========================\n")
    
    return _process_resources(query, query)


# =====================================================
# Core Processing Engine
# =====================================================

def _process_resources(
    search_query: str,
    display_context: str
):
    """
    The shared engine for fetching, ranking, and scoring
    resources across all platforms.
    """

    # -------------------------------------------------
    # Retrieve Stack Overflow Results
    # -------------------------------------------------

    stackoverflow = search_stackoverflow(

        search_query

    )

    # -------------------------------------------------
    # Retrieve Reddit Results
    # -------------------------------------------------

    reddit = search_reddit(

        search_query

    )

    # -------------------------------------------------
    # Retrieve Oracle Forum Results
    # -------------------------------------------------

    oracle_service = OracleService()
    
    oracle_forums = []

    # Only fetch Oracle data if the query suggests database/oracle context
    if "ora-" in search_query.lower() or "oracle" in search_query.lower():
        
        oracle_forums = oracle_service.get_oracle_discussions(
            
            search_query
            
        )

        # Map question_body to summary so rank_documents can parse it normally
        for item in oracle_forums:
            
            item["summary"] = item.get("question_body", "")

    # -------------------------------------------------
    # Semantic Ranking
    # Stack Overflow
    # -------------------------------------------------

    print("\n========================")
    print("SEMANTIC RANKING")
    print("Ranking Stack Overflow Results")
    print("========================")

    stackoverflow = rank_documents(

        search_query,

        stackoverflow

    )

    # -------------------------------------------------
    # Semantic Ranking
    # Reddit
    # -------------------------------------------------

    print("\n========================")
    print("SEMANTIC RANKING")
    print("Ranking Reddit Results")
    print("========================")

    reddit = rank_documents(

        search_query,

        reddit

    )

    filtered_reddit = []

    for resource in reddit:
        
        if resource.get("semantic_score", 0.0) >= 0.40:
            
            filtered_reddit.append(

                resource

            )

    reddit = filtered_reddit
    
    # -------------------------------------------------
    # Semantic Ranking
    # Oracle Forums
    # -------------------------------------------------

    print("\n========================")
    print("SEMANTIC RANKING")
    print("Ranking Oracle Forums Results")
    print("========================")

    if oracle_forums:
        
        oracle_forums = rank_documents(
            
            search_query,
            
            oracle_forums
            
        )
        
        filtered_oracle = []
        
        for resource in oracle_forums:
            
            if resource.get("semantic_score", 0.0) >= SEMANTIC_THRESHOLD:
                
                filtered_oracle.append(
                    
                    resource
                    
                )
                
        oracle_forums = filtered_oracle

    # -------------------------------------------------
    # Filter Stack Overflow Results
    # -------------------------------------------------

    print("\n========================")
    print("FILTERING STACK OVERFLOW")
    print("========================")

    filtered_stackoverflow = []

    for resource in stackoverflow:

        semantic_score = resource.get(

            "semantic_score",

            0.0

        )

        if semantic_score >= SEMANTIC_THRESHOLD:

            filtered_stackoverflow.append(

                resource

            )

    print(
        f"Retained {len(filtered_stackoverflow)} "
        f"of {len(stackoverflow)} Stack Overflow results."
    )

    stackoverflow = filtered_stackoverflow

    # -------------------------------------------------
    # Resource Quality Scoring
    # -------------------------------------------------

    if len(stackoverflow) > 0:

        stackoverflow = add_quality_scores(

            stackoverflow

        )

    # -------------------------------------------------
    # Print Ranked Stack Overflow Results
    # -------------------------------------------------

    print("\n========================")
    print("FINAL STACK OVERFLOW RESULTS")
    print("========================")

    if len(stackoverflow) == 0:

        print("No Stack Overflow resources passed the semantic threshold.\n")

    else:

        for index, resource in enumerate(

            stackoverflow,

            start=1

        ):

            print(

                f"{index}. {resource['title']}"

            )

            print(

                f"Semantic Similarity : "

                f"{resource['semantic_score']}"

            )

            print(

                f"Quality Score       : "

                f"{resource['resource_quality']['score']}"

            )

            print(

                f"Quality Label       : "

                f"{resource['resource_quality']['label']}"

            )

            print()

    # -------------------------------------------------
    # Print Ranked Reddit Results
    # -------------------------------------------------

    print("========================")
    print("FINAL REDDIT RESULTS")
    print("========================")

    if len(reddit) == 0:

        print("No Reddit discussions found.\n")

    else:

        for index, resource in enumerate(

            reddit,

            start=1

        ):

            print(

                f"{index}. {resource['title']}"

            )

            print(

                f"Semantic Similarity : "

                f"{resource['semantic_score']}"

            )

            print()

    # -------------------------------------------------
    # Print Ranked Oracle Results
    # -------------------------------------------------

    print("========================")
    print("FINAL ORACLE FORUMS RESULTS")
    print("========================")

    if len(oracle_forums) == 0:

        print("No Oracle Forums discussions found.\n")

    else:

        for index, resource in enumerate(
            
            oracle_forums,
            
            start=1
            
        ):

            print(
                
                f"{index}. {resource['title']}"
                
            )

            print(
                
                f"Semantic Similarity : "
                
                f"{resource['semantic_score']}"
                
            )

            print()

    # -------------------------------------------------
    # Return Response
    # -------------------------------------------------

    return {

        "context": display_context,

        "stackoverflow": stackoverflow,

        "reddit": reddit,
        
        "oracle_forums": oracle_forums

    }