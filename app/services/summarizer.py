"""
summarizer.py

Hierarchical AI Summarization Service

Uses Facebook BART-Large-CNN to summarize the
complete Wikipedia article using a hierarchical approach.

Pipeline

Full Article
      │
      ▼
Split into token chunks
      │
      ▼
Summarize each chunk
      │
      ▼
Merge summaries
      │
      ▼
Final summarization
"""

from transformers import pipeline



# =====================================================
# Load Model Once
# =====================================================

print("\nLoading DistilBART Summarization Model...")



summarizer = pipeline(
    task="summarization",
    model="sshleifer/distilbart-cnn-12-6",
    tokenizer="sshleifer/distilbart-cnn-12-6"
)

tokenizer = summarizer.tokenizer

print("DistilBART loaded successfully.\n")


# =====================================================
# Split Article into Token Chunks
# =====================================================

def split_into_chunks(
    text: str,
    max_tokens: int = 1000
):
    """
    Split article into token chunks.

    Using tokenizer tokens guarantees every chunk
    stays below the model limit (1024 tokens).
    """

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    chunks = []

    for i in range(0, len(token_ids), max_tokens):

        chunk_ids = token_ids[i:i + max_tokens]

        chunk_text = tokenizer.decode(
            chunk_ids,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=True
        )

        chunks.append(chunk_text)

    return chunks


# =====================================================
# Summarize One Chunk
# =====================================================

def summarize_chunk(chunk: str) -> str:
    """
    Summarize a single chunk.
    """

    result = summarizer(
        chunk,
        max_length=140,
        min_length=60,
        truncation=True,
        do_sample=False,
        num_beams=2,
        length_penalty=1.0,
        early_stopping=True
    )

    return result[0]["summary_text"]


# =====================================================
# Generate AI Summary
# =====================================================

def generate_ai_summary(article_text: str) -> str:
    """
    Generate a hierarchical summary of an
    entire Wikipedia article.
    """

    if not article_text.strip():
        return ""

    try:

        print("\n========================")
        print("AI SUMMARIZATION")
        print("========================")

        # -------------------------------------------------
        # Step 1
        # Split article
        # -------------------------------------------------
        article_text = prepare_article_for_summary(article_text)
        chunks = split_into_chunks(article_text)

        print(f"Article split into {len(chunks)} chunks.")

        # -------------------------------------------------
        # Step 2
        # Summarize every chunk
        # -------------------------------------------------

        chunk_summaries = []

        for index, chunk in enumerate(chunks, start=1):

            print(f"Summarizing chunk {index}/{len(chunks)}")

            summary = summarize_chunk(chunk)

            chunk_summaries.append(summary)

        # -------------------------------------------------
        # Step 3
        # Merge summaries
        # -------------------------------------------------

        combined_summary = " ".join(chunk_summaries)

        print("\nIntermediate summaries merged.")

        # -------------------------------------------------
        # Step 4
        # Final summarization
        # -------------------------------------------------

        final_result = summarizer(
            combined_summary,
            max_length=220,
            min_length=100,
            truncation=True,
            do_sample=False,
            num_beams=4,
            length_penalty=2.0,
            early_stopping=True
        )

        final_summary = final_result[0]["summary_text"]

        print("\n========================")
        print("AI SUMMARY GENERATED")
        print("========================\n")

        return final_summary

    except Exception as e:

        print("\n========================")
        print("AI SUMMARY FAILED")
        print("========================")

        print(e)

        return "AI summary could not be generated."
def prepare_article_for_summary(
    article_text: str,
    max_words: int = 2000
) -> str:
    """
    Keep only the first portion of the article.

    Most Wikipedia articles contain the most important
    information near the beginning. Limiting the input
    dramatically reduces summarization time while
    preserving summary quality.
    """

    words = article_text.split()

    if len(words) <= max_words:
        return article_text

    return " ".join(words[:max_words])