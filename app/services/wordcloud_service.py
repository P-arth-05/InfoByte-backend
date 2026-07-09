"""
wordcloud_service.py

Phase 5.4
Word Cloud Generation

This module generates a word cloud from the cleaned
Wikipedia article text.

Pipeline

Cleaned Article Text
        ↓
Text Preprocessing
        ↓
TF-IDF Keyword Extraction
        ↓
Word Cloud Generation
        ↓
Base64 PNG
"""

import re
import string

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
    ENGLISH_STOP_WORDS
)

from wordcloud import WordCloud

from io import BytesIO

import base64

from PIL import Image


# =====================================================
# Configuration
# =====================================================

MAX_WORDS = 80

IMAGE_WIDTH = 1200

IMAGE_HEIGHT = 700

BACKGROUND_COLOR = "white"


# =====================================================
# Custom Stopwords
# =====================================================

CUSTOM_STOPWORDS = {

    # Wikipedia words

    "article",
    "articles",
    "citation",
    "citations",
    "reference",
    "references",
    "edit",
    "editing",
    "page",
    "pages",
    "external",
    "links",
    "category",
    "categories",
    "section",

    # Generic English

    "also",
    "however",
    "therefore",
    "thus",
    "although",
    "many",
    "much",
    "several",
    "using",
    "used",
    "use",
    "one",
    "two",
    "three",
    "first",
    "second",
    "new",
    "old",
    "made",
    "make",
    "including",
    "includes",
    "example",
    "examples",
    "known",
    "called",
    "within",
    "among",
    "across",
    "since",
    "often",
    "well",
    "may",
    "might",
    "would",
    "could",
    "whose",
    "became",
    "become",

    # HTML leftovers

    "nbsp",

    # Months

    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",

        # Technical filler words

    "language",
    "languages",
    "program",
    "programs",
    "programming",
    "software",
    "system",
    "systems",
    "feature",
    "features",
    "function",
    "functions",
    "implementation",
    "implementations",
    "implemented",
    "include",
    "includes",
    "including",
    "support",
    "supports",
    "supported",
    "provide",
    "provides",
    "provided",
    "standard",
    "standards",
    "library",
    "libraries",
    "version",
    "versions",
    "release",
    "released",
    "development",
    "developed",
    "developer",
    "developers",
    "computer",
    "computers",
    "application",
    "applications",
    "project",
    "projects",
    "code",
    "based",
    "type",
    "types",
    "data",
    "information",
    "process",
    "processing",
    "user",
    "users",
    "service",
    "services",
    "tool",
    "tools",
    "file",
    "files",
    "work",
    "works",
    "working",
    "create",
    "created",
    "creating",
    "time",
    "used",
    "available",

}

# =====================================================
# Combined Stopwords
# =====================================================

STOPWORDS = list(
    ENGLISH_STOP_WORDS.union(CUSTOM_STOPWORDS)
)


# =====================================================
# Text Preprocessing
# =====================================================

def preprocess_text(text: str) -> str:
    """
    Clean article text before TF-IDF.

    Returns
    -------
    Cleaned string.
    """

    text = text.lower()

    text = re.sub(r"\[[0-9]+\]", " ", text)

    text = re.sub(r"http\S+", " ", text)

    text = re.sub(r"\d+", " ", text)

    text = text.translate(
        str.maketrans(
            "",
            "",
            string.punctuation
        )
    )

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =====================================================
# TF-IDF Keyword Extraction
# =====================================================

def extract_keywords(text: str) -> dict:
    """
    Compute TF-IDF weights.

    Returns
    -------
    Dictionary

    {
        word: weight
    }
    """

    cleaned = preprocess_text(text)

    vectorizer = TfidfVectorizer(

    stop_words=STOPWORDS,

    max_features=80,

    ngram_range=(1, 1),

    token_pattern=r"\b[a-zA-Z]{3,}\b",

    lowercase=True

    )

    matrix = vectorizer.fit_transform([cleaned])

    feature_names = vectorizer.get_feature_names_out()

    scores = matrix.toarray()[0]

    keywords = {}

    for word, score in zip(feature_names, scores):

        keywords[word] = float(score)

    return keywords
# =====================================================
# Generate Word Cloud Image
# =====================================================

def generate_wordcloud_image(keywords: dict) -> Image.Image:
    """
    Generate a WordCloud image from TF-IDF keyword scores.

    Parameters
    ----------
    keywords : dict
        Dictionary containing

        {
            word: tfidf_score
        }

    Returns
    -------
    PIL.Image
    """

    if not keywords:

        raise ValueError(
            "No keywords available for word cloud generation."
        )

    wordcloud = WordCloud(
        width=IMAGE_WIDTH,
        height=IMAGE_HEIGHT,
        background_color=BACKGROUND_COLOR,
        max_words=MAX_WORDS,
        stopwords=set(STOPWORDS),
        collocations=False,
        prefer_horizontal=0.95,
        normalize_plurals=True,
        min_font_size=12,
        relative_scaling=0.6
    ).generate_from_frequencies(keywords)

    image = wordcloud.to_image()

    return image


# =====================================================
# Convert Image to Base64
# =====================================================

def image_to_base64(image: Image.Image) -> str:
    """
    Convert a PIL Image into a Base64 string.

    Returns
    -------
    str
    """

    buffer = BytesIO()

    image.save(

        buffer,

        format="PNG"

    )

    image_bytes = buffer.getvalue()

    encoded = base64.b64encode(

        image_bytes

    ).decode("utf-8")

    return encoded


# =====================================================
# Generate Base64 Word Cloud
# =====================================================

def generate_wordcloud_base64(keywords: dict) -> str:
    """
    Convenience wrapper.

    Parameters
    ----------
    keywords : dict

    Returns
    -------
    Base64 encoded PNG.
    """

    image = generate_wordcloud_image(keywords)

    encoded = image_to_base64(image)

    return encoded
# =====================================================
# Public API
# =====================================================

def generate_wordcloud(article_text: str) -> str:
    """
    Generate a Base64 encoded word cloud from the
    cleaned Wikipedia article.

    Parameters
    ----------
    article_text : str
        Full cleaned Wikipedia article text.

    Returns
    -------
    str
        Base64 encoded PNG image.
    """

    print("\n========================")
    print("WORD CLOUD GENERATION")
    print("========================")

    try:

        keywords = extract_keywords(article_text)

        print(f"Keywords extracted : {len(keywords)}")

        encoded_image = generate_wordcloud_base64(
            keywords
        )

        print("\n========================")
        print("WORD CLOUD GENERATED")
        print("========================\n")

        return encoded_image

    except Exception as error:

        print("\n========================")
        print("WORD CLOUD FAILED")
        print("========================")
        print(error)
        print("========================\n")

        return ""


# =====================================================
# Standalone Testing
# =====================================================

if __name__ == "__main__":

    sample_text = """

    Python is a high-level, general-purpose programming
    language. Python emphasizes code readability through
    significant indentation.

    Python supports multiple programming paradigms,
    including procedural programming,
    object-oriented programming,
    and functional programming.

    Python has a large standard library.

    Python is widely used in machine learning,
    artificial intelligence,
    cybersecurity,
    web development,
    automation,
    scripting,
    scientific computing,
    and data science.

    Guido van Rossum created Python.

    """

    encoded = generate_wordcloud(sample_text)

    print("Base64 Length :", len(encoded))

    print("\nFirst 120 Characters\n")

    print(encoded[:120])