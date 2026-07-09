"""
routes.py

Defines all API routes for the InfoByte application.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.payload import (
    SearchRequest,
    SearchResponse,
    ArticleRequest,
    ResourcesRequest,
    ResourcesResponse,
    OracleErrorRequest,
    OracleErrorResponse
)

from app.utils.validators import validate_query

from app.services.search_service import search
from app.services.article_service import get_article

from app.services.resources_service import (
    get_resources,
    get_direct_resources
)

from app.services.oracle_service import get_oracle_error_thread

from app.api.qa import router as qa_router

router = APIRouter()


# =====================================================
# Home
# =====================================================

@router.get("/")
async def home():

    return {
        "message": "Welcome to InfoByte API"
    }


# =====================================================
# Search Endpoint
# =====================================================

@router.post(
    "/search",
    response_model=SearchResponse
)
async def search_route(request: SearchRequest):

    query = validate_query(request.query)

    result = search(query)

    return SearchResponse(**result)


# =====================================================
# Article Selection Endpoint
# =====================================================

@router.post(
    "/article",
    response_model=SearchResponse
)
async def article_route(request: ArticleRequest):

    result = get_article(

        normalized_query=request.normalized_query,

        pageid=request.pageid,

        title=request.title,

        url=request.url

    )

    return SearchResponse(**result)


# =====================================================
# Resources Endpoint (Wikipedia Anchored)
# =====================================================

@router.post(
    "/resources",
    response_model=ResourcesResponse
)
async def resources_route(request: ResourcesRequest):

    result = get_resources(

        article_title=request.article_title,

        context=request.context

    )

    return ResourcesResponse(
        **result
    )


# =====================================================
# Direct Search Endpoint (Bypass Lane)
# =====================================================

@router.post(
    "/search/direct",
    response_model=ResourcesResponse
)
async def direct_search_route(request: SearchRequest):
    """
    Bypasses the Wikipedia anchor.
    Directly searches Stack Overflow, Reddit, and Oracle Forums
    based on the raw user query (e.g., 'ora-29273').
    """
    
    try:

        result = get_direct_resources(

            query=request.query

        )

        return ResourcesResponse(
            **result
        )

    except Exception as e:

        raise HTTPException(
            status_code=500, 
            detail=f"Failed to fetch direct resources: {str(e)}"
        )


# =====================================================
# Oracle Error Lookup Endpoint (New)
# =====================================================

@router.post(
    "/oracle/error",
    response_model=OracleErrorResponse
)
async def oracle_error_route(request: OracleErrorRequest):
    """
    Looks up an Oracle error code, utilizes SerpAPI to find the thread,
    and dynamically scrapes it using headless Chromium via Playwright.
    """
    try:
        result = await get_oracle_error_thread(error_code=request.error_code)

        if not result:
            raise HTTPException(
                status_code=404, 
                detail="No matching Oracle forum thread found for this error code."
            )

        return OracleErrorResponse(**result)

    except RuntimeError as e:
        raise HTTPException(
            status_code=502, 
            detail=f"External service error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Failed to fetch Oracle thread: {str(e)}"
        )


# =====================================================
# Include Additional Routers
# =====================================================

router.include_router(qa_router)