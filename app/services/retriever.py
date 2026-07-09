"""
retriever.py

Phase 6

Semantic Retriever

Responsible for retrieving the most relevant
Wikipedia sections for a user question before
passing them to the Question Answering model.

Pipeline

Question
    ↓
MiniLM Embedding
    ↓
Section Embeddings
    ↓
Cosine Similarity
    ↓
Top K Sections
"""

from sentence_transformers import util

# Reuse the MiniLM model already loaded
from app.services.semantic_ranker import model


# =====================================================
# Configuration
# =====================================================

TOP_K = 3


# =====================================================
# Embed Question
# =====================================================

def embed_question(
    question: str
):
    """
    Convert a user question into
    a MiniLM embedding.
    """

    return model.encode(
        question,
        convert_to_tensor=True
    )


# =====================================================
# Embed Sections
# =====================================================

def embed_sections(
    sections: list[dict]
):
    """
    Encode every cleaned article section.

    Parameters
    ----------
    sections

    [

        {

            "heading": "...",

            "text": "..."

        }

    ]

    Returns
    -------

    Tensor
    """

    texts = []

    for section in sections:

        heading = section.get(
            "heading",
            ""
        )

        text = section.get(
            "text",
            ""
        )

        combined = f"{heading}\n\n{text}"

        texts.append(
            combined
        )

    return model.encode(
        texts,
        convert_to_tensor=True
    )


# =====================================================
# Compute Similarity
# =====================================================

def compute_similarity(
    question_embedding,
    section_embeddings
):
    """
    Compute cosine similarity between the
    user question and every article section.
    """

    similarities = util.cos_sim(
        question_embedding,
        section_embeddings
    )[0]

    return similarities
# =====================================================
# Rank Sections
# =====================================================

def rank_sections(
    question: str,
    sections: list[dict]
) -> list[dict]:
    """
    Rank every article section according
    to semantic similarity with the user's
    question.

    Returns
    -------
    [

        {

            "heading": "...",

            "text": "...",

            "semantic_score": 0.92

        }

    ]
    """

    if not sections:
        return []

    # ---------------------------------------------
    # Encode question
    # ---------------------------------------------

    question_embedding = embed_question(
        question
    )

    # ---------------------------------------------
    # Encode sections
    # ---------------------------------------------

    section_embeddings = embed_sections(
        sections
    )

    # ---------------------------------------------
    # Compute similarities
    # ---------------------------------------------

    similarities = compute_similarity(

        question_embedding,

        section_embeddings

    )

    # ---------------------------------------------
    # Attach scores
    # ---------------------------------------------

    ranked_sections = []

    for similarity, section in zip(

        similarities,

        sections

    ):

        ranked_sections.append(

            {

                "heading": section["heading"],

                "text": section["text"],

                "semantic_score": round(
                    float(similarity),
                    4
                )

            }

        )

    # ---------------------------------------------
    # Sort descending
    # ---------------------------------------------

    ranked_sections.sort(

        key=lambda section:
        section["semantic_score"],

        reverse=True

    )

    return ranked_sections


# =====================================================
# Retrieve Top Sections
# =====================================================

def retrieve_top_sections(
    question: str,
    sections: list[dict],
    top_k: int = TOP_K
) -> list[dict]:
    """
    Retrieve the most relevant sections
    for a given user question.

    Parameters
    ----------
    question : str

    sections : list

    top_k : int

    Returns
    -------

    [

        {

            "heading": "...",

            "text": "...",

            "semantic_score": ...

        }

    ]
    """

    ranked_sections = rank_sections(

        question,

        sections

    )

    return ranked_sections[:top_k]
# =====================================================
# Build QA Context
# =====================================================

def build_context(
    retrieved_sections: list[dict]
) -> str:
    """
    Combine the retrieved sections into a
    single context string for the QA model.
    """

    context = []

    for section in retrieved_sections:

        heading = section["heading"]

        text = section["text"]

        context.append(

            f"{heading}\n{text}"

        )

    return "\n\n".join(context)


# =====================================================
# Public API
# =====================================================

def retrieve_context(
    question: str,
    sections: list[dict],
    top_k: int = TOP_K
) -> dict:
    """
    Retrieve the most relevant context
    for a user question.

    Returns

    {
        "context": "...",

        "sections": [...],

        "top_score": 0.95
    }
    """

    print("\n========================")
    print("SEMANTIC RETRIEVAL")
    print("========================")

    retrieved_sections = retrieve_top_sections(

        question,

        sections,

        top_k

    )

    if not retrieved_sections:

        print("No relevant sections found.\n")

        return {

            "context": "",

            "sections": [],

            "top_score": 0.0

        }

    context = build_context(

        retrieved_sections

    )

    print(
        f"Retrieved {len(retrieved_sections)} sections."
    )

    print(
        f"Highest Similarity : {retrieved_sections[0]['semantic_score']}"
    )

    print("========================\n")

    return {

        "context": context,

        "sections": retrieved_sections,

        "top_score": retrieved_sections[0][
            "semantic_score"
        ]

    }


# =====================================================
# Standalone Testing
# =====================================================

if __name__ == "__main__":

    sample_sections = [

        {

            "heading": "History",

            "text": """
Python was created by Guido van Rossum.
Development started during the late 1980s.
Python was first released in 1991.
"""

        },

        {

            "heading": "Applications",

            "text": """
Python is widely used in machine learning,
artificial intelligence,
web development,
automation,
cybersecurity,
cloud computing,
and scientific computing.
"""

        },

        {

            "heading": "Syntax",

            "text": """
Python emphasizes readability.
Indentation is used to define blocks.
It supports object-oriented,
procedural and functional programming.
"""

        }

    ]

    question = "Who created Python?"

    result = retrieve_context(

        question,

        sample_sections

    )

    print("\n========================")
    print("TOP RETRIEVED SECTIONS")
    print("========================\n")

    for index, section in enumerate(

        result["sections"],

        start=1

    ):

        print(f"{index}.")

        print(

            "Heading :",

            section["heading"]

        )

        print(

            "Score   :",

            section["semantic_score"]

        )

        print()

    print("========================")
    print("FINAL CONTEXT")
    print("========================\n")

    print(result["context"])