"""
stackoverflow_quality.py

Computes a Resource Quality Score for Stack Overflow
results using multiple quality signals.

This module DOES NOT search Stack Overflow.
It only scores already-ranked results.

Quality Signals
---------------
1. Semantic Similarity
2. Stack Overflow Score (Upvotes)
3. Accepted Answer
4. Number of Answers
5. View Count
"""

import math


# =====================================================
# Configuration
# =====================================================

MAX_SO_SCORE = 5000
MAX_VIEW_COUNT = 1_000_000
MAX_ANSWER_COUNT = 20


# =====================================================
# Normalize Functions
# =====================================================

def normalize_score(score: int) -> float:
    """
    Normalize Stack Overflow upvote score
    between 0 and 1.
    """

    score = max(0, score)

    return min(
        math.log1p(score) /
        math.log1p(MAX_SO_SCORE),
        1.0
    )


def normalize_views(view_count: int) -> float:
    """
    Normalize view count.
    """

    view_count = max(0, view_count)

    return min(
    math.log1p(view_count) /
    math.log1p(MAX_VIEW_COUNT),
    1.0
    )


def normalize_answers(answer_count: int) -> float:
    """
    Normalize answer count.
    """

    answer_count = max(0, answer_count)

    return min(answer_count / MAX_ANSWER_COUNT, 1.0)


# =====================================================
# Quality Label
# =====================================================

def quality_label(score: float) -> str:
    """
    Convert numerical score into
    human-readable quality.
    """

    if score >= 9:

        return "Excellent"

    elif score >= 7:

        return "Very Helpful"

    elif score >= 5:

        return "Helpful"

    elif score >= 3:

        return "Fair"

    else:

        return "Low"


# =====================================================
# Compute Quality Score
# =====================================================

def compute_quality(result: dict):
    """
    Compute resource quality for one
    Stack Overflow result.
    """

    semantic = result.get(
        "semantic_score",
        0.0
    )

    votes = normalize_score(
        result.get("score", 0)
    )

    answers = normalize_answers(
        result.get("answer_count", 0)
    )

    views = normalize_views(
        result.get("view_count", 0)
    )

    accepted = 1.0 if result.get(
    "accepted_answer_id"
    ) is not None else 0.0

    # -------------------------------------------------
    # Weighted Quality Formula
    # -------------------------------------------------

    quality = (

        0.40 * semantic +

        0.25 * votes +

        0.15 * accepted +

        0.10 * answers +

        0.10 * views

    )

    quality = round(
        quality * 10,
        2
    )

    result["resource_quality"] = {

        "score": quality,

        "label": quality_label(quality)

    }

    return result


# =====================================================
# Rank All Results
# =====================================================

def add_quality_scores(results):
    """
    Compute quality score for every
    Stack Overflow result.
    """

    print("\n========================")
    print("STACK OVERFLOW QUALITY")
    print("========================")

    enriched = []

    for result in results:

        enriched_result = compute_quality(result)

        print(
            f"{enriched_result['title']}"
        )

        print(
            f"Quality : "
            f"{enriched_result['resource_quality']['score']} "
            f"({enriched_result['resource_quality']['label']})"
        )

        print()

        enriched.append(enriched_result)

    print("========================\n")

    enriched.sort(

    key=lambda resource:

    resource["resource_quality"]["score"],

    reverse=True

   )

    return enriched


# =====================================================
# Standalone Testing
# =====================================================

if __name__ == "__main__":

    sample = [
        {
            "title": "Python List Comprehension",
            "semantic_score": 0.93,
            "score": 1800,
            "view_count": 820000,
            "answer_count": 18,
            "accepted_answer_id": 123456
        },

        {
            "title": "Random Python Question",
            "semantic_score": 0.58,
            "score": 35,
            "view_count": 12000,
            "answer_count": 2,
            "accepted_answer_id": None
      }
    ]

    scored = add_quality_scores(sample)

    print(scored)   