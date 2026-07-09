"""
semantic_ranker.py

Uses Sentence Transformers (MiniLM) to rank documents
according to their semantic similarity with the user's query.

This module is reusable for:
- Stack Overflow results
- Reddit results
- Any future text documents
"""

from sentence_transformers import SentenceTransformer, util


# ---------------------------------------------------------
# Load MiniLM model only once when the server starts
# ---------------------------------------------------------

print("\nLoading MiniLM Semantic Ranking Model...")

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

print("MiniLM loaded successfully.\n")


# ---------------------------------------------------------
# Semantic Ranking Function
# ---------------------------------------------------------

def rank_documents(query: str, documents: list) -> list:
    """
    Ranks a list of documents according to semantic similarity
    with the given query.

    Parameters
    ----------
    query : str
        User search query after query builder.

    documents : list
        List of dictionaries.

        Each dictionary should contain at least

        {
            "title": "...",
            "summary": "..."
        }

        OR

        {
            "title": "...",
            "preview": "..."
        }

    Returns
    -------
    list

        Same list sorted in descending semantic similarity.
    """

    # Return immediately if list is empty
    if not documents:
        return []

    # -----------------------------------------------------
    # Encode user query
    # -----------------------------------------------------

    query_embedding = model.encode(
        query,
        convert_to_tensor=True
    )

    # -----------------------------------------------------
    # Build document texts
    # -----------------------------------------------------

    document_texts = []

    for document in documents:

        title = document.get("title", "")

        # Stack Overflow uses "summary"
        summary = document.get("summary", "")

        # Reddit uses "preview"
        preview = document.get("preview", "")

        combined_text = f"{title} {summary} {preview}"

        document_texts.append(combined_text)

    # -----------------------------------------------------
    # Encode documents
    # -----------------------------------------------------

    document_embeddings = model.encode(
        document_texts,
        convert_to_tensor=True
    )

    # -----------------------------------------------------
    # Compute cosine similarities
    # -----------------------------------------------------

    similarities = util.cos_sim(
        query_embedding,
        document_embeddings
    )[0]

    # -----------------------------------------------------
    # Attach similarity scores
    # -----------------------------------------------------

    ranked_documents = []

    for similarity, document in zip(similarities, documents):

        document["semantic_score"] = round(
            float(similarity),
            4
        )

        ranked_documents.append(document)

    # -----------------------------------------------------
    # Sort by semantic similarity
    # -----------------------------------------------------

    ranked_documents.sort(
        key=lambda x: x["semantic_score"],
        reverse=True
    )

    return ranked_documents