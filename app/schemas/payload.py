"""
payload.py

Defines all request and response schemas for InfoByte.
"""

from typing import Optional

from pydantic import (
    BaseModel,
    Field,
    field_validator
)


# =====================================================
# Search Request
# =====================================================

class SearchRequest(BaseModel):

    query: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Enter the word you want to search."
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError(
                "Query cannot be empty or contain only whitespace."
            )

        return value


# =====================================================
# Article Selection Request
# =====================================================

class ArticleRequest(BaseModel):
    """
    Sent by the frontend after the user selects one
    of the Wikipedia search results.
    """

    normalized_query: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Normalized search query entered by the user."
    )

    pageid: int = Field(
        ...,
        description="Wikipedia Page ID of the selected article."
    )

    title: str = Field(
        ...,
        description="Title of the selected Wikipedia article."
    )

    url: str = Field(
        ...,
        description="Wikipedia URL of the selected article."
    )

    @field_validator("normalized_query")
    @classmethod
    def validate_query(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError(
                "Query cannot be empty."
            )

        return value


# =====================================================
# Wikipedia Search Option
# =====================================================

class SearchOption(BaseModel):

    title: str

    pageid: int

    snippet: str

    url: str


# =====================================================
# Article Summary
# =====================================================

class ArticleSummary(BaseModel):
    """
    Contains both the original Wikipedia summary
    and the AI-generated summary.
    """

    wikipedia: list[str]

    ai: str


# =====================================================
# Search Response
# =====================================================

class SearchResponse(BaseModel):

    query: str

    status: str
    """
    success
    not_found
    multiple_results
    """

    title: Optional[str] = None

    pageid: Optional[int] = None

    url: Optional[str] = None

    summary: Optional[ArticleSummary] = None

    headings: Optional[list[str]] = None

    options: Optional[list[SearchOption]] = None

    word_cloud: Optional[str] = None

    message: Optional[str] = None


# =====================================================
# Resources Request
# =====================================================

class ResourcesRequest(BaseModel):

    article_title: str = Field(
        ...,
        description="Wikipedia article title."
    )

    context: str = Field(
        ...,
        min_length=3,
        max_length=300,
        description="User context."
    )

    @field_validator("article_title")
    @classmethod
    def validate_title(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Article title cannot be empty."
            )

        return value

    @field_validator("context")
    @classmethod
    def validate_context(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Context cannot be empty."
            )

        return value


# =====================================================
# Stack Overflow Quality
# =====================================================

class ResourceQuality(BaseModel):

    score: float

    label: str


# =====================================================
# Stack Overflow Resource
# =====================================================

class ResourceItem(BaseModel):

    question_id: int

    title: str

    url: str

    summary: str

    score: int

    tags: list[str]

    answer_count: int

    view_count: int

    is_answered: bool

    accepted_answer_id: Optional[int] = None

    semantic_score: float

    resource_quality: ResourceQuality


# =====================================================
# Reddit Resource
# =====================================================

class RedditItem(BaseModel):

    title: str

    url: str

    preview: str

    semantic_score: float


# =====================================================
# Oracle Forums Resource
# =====================================================

class OracleReply(BaseModel):

    author: str
    
    body: str
    
    is_accepted_solution: bool
    
    date: Optional[str] = None


class OracleForumItem(BaseModel):

    title: str
    
    url: str
    
    question_body: str
    
    replies: list[OracleReply]
    
    semantic_score: Optional[float] = 0.0


# =====================================================
# Resources Response
# =====================================================

class ResourcesResponse(BaseModel):

    context: str

    stackoverflow: list[ResourceItem]

    reddit: list[RedditItem]
    
    oracle_forums: list[OracleForumItem]


# =====================================================
# Question Answering Request
# =====================================================

class QARequest(BaseModel):
    """
    Request payload for the Question Answering endpoint.
    """

    pageid: int = Field(
        ...,
        gt=0,
        description="Wikipedia Page ID."
    )

    question: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Natural language question."
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Question cannot be empty."
            )

        return value


# =====================================================
# Question Answering Response
# =====================================================

class RetrievedSection(BaseModel):

    heading: str

    semantic_score: float

class QAResponse(BaseModel):

    question: str

    answer: str

    confidence: float

    retrieved_sections: list[RetrievedSection]


# =====================================================
# Oracle Error Specific Payloads (New)
# =====================================================

class OracleErrorRequest(BaseModel):
    error_code: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Oracle error code to search, e.g., ORA-00001"
    )

class OracleErrorResponse(BaseModel):
    url: str = Field(..., description="URL of the scraped forum thread")
    title: str = Field(..., description="Title of the forum thread")
    question: str = Field(..., description="The original post/question")
    replies: list[str] = Field(default_factory=list, description="List of replies")