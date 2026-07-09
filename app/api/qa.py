"""
qa.py

Phase 6

Question Answering API

Provides a REST endpoint for asking
natural-language questions about a
previously cached Wikipedia article.

Pipeline

Client
    ↓
POST /ask
    ↓
Load Cached Article
    ↓
Question Answering Service
    ↓
Return Answer
"""

from fastapi import APIRouter
from fastapi import HTTPException

from app.db.database import get_cached_article

from app.schemas.payload import (
    QARequest,
    QAResponse
)

from app.services.question_answering import (
    answer_question
)


# =====================================================
# Router
# =====================================================

router = APIRouter(
    prefix="/qa",
    tags=["Question Answering"]
)


# =====================================================
# Ask Question
# =====================================================

@router.post(
    "/ask",
    response_model=QAResponse,
    summary="Ask a question about a cached article"
)
def ask_question(
    payload: QARequest
):
    """
    Answer a natural-language question
    using a previously cached article.
    """

    print("\n========================")
    print("QUESTION ANSWERING REQUEST")
    print("========================")

    print(f"Page ID  : {payload.pageid}")
    print(f"Question : {payload.question}")

    # ---------------------------------------------
    # Fetch Cached Article
    # ---------------------------------------------

    article = get_cached_article(
        payload.pageid
    )

    if article is None:

        raise HTTPException(

            status_code=404,

            detail=(
                "Article not found in cache. "
                "Fetch the article first using "
                "POST /article."
            )

        )
    # ---------------------------------------------
    # Extract Sections
    # ---------------------------------------------

    sections = article.get(
        "sections",
        []
    )

    if not sections:

        raise HTTPException(

            status_code=404,

            detail=(
                "No article sections were found "
                "for this cached article."
            )

        )

    # ---------------------------------------------
    # Run Question Answering
    # ---------------------------------------------

    result = answer_question(

        question=payload.question,

        sections=sections

    )

    # ---------------------------------------------
    # Validate Result
    # ---------------------------------------------

    if not result["answer"]:

        raise HTTPException(

            status_code=500,

            detail=(
                "Unable to generate an answer."
            )

        )

    # ---------------------------------------------
    # Build Response
    # ---------------------------------------------

    response = QAResponse(

        question=result["question"],

        answer=result["answer"],

        confidence=result["confidence"],

        retrieved_sections=[

            {

                "heading": section["heading"],

                "semantic_score": section[
                    "semantic_score"
                ]

            }

            for section in result[
                "retrieved_sections"
            ]

        ]

    )
    print("\n========================")
    print("QUESTION ANSWERED")
    print("========================")

    print(f"Confidence : {response.confidence}")

    print(
        f"Retrieved Sections : "
        f"{len(response.retrieved_sections)}"
    )

    print("========================\n")

    return response