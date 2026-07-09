"""
cleaning.py

Responsible for cleaning

1. Wikipedia articles
2. Stack Overflow question bodies
3. Oracle Forum threads (New)
"""

import re
from bs4 import BeautifulSoup


# =====================================================
# Wikipedia Cleaning
# =====================================================

def clean_article(article: dict) -> dict:
    """
    Clean an entire parsed Wikipedia article.

    Returns

    {
        title,
        summary,
        full_text,
        headings,
        sections
    }
    """

    # ---------------------------------------------
    # Clean Wikipedia summary
    # ---------------------------------------------

    cleaned_summary = []

    for paragraph in article["summary"]:

        cleaned_summary.append(
            clean_paragraph(paragraph)
        )

    # ---------------------------------------------
    # Clean ALL article paragraphs
    # ---------------------------------------------

    cleaned_paragraphs = []

    for paragraph in article["paragraphs"]:

        cleaned = clean_paragraph(paragraph)

        if cleaned:

            cleaned_paragraphs.append(cleaned)

    full_text = "\n\n".join(
        cleaned_paragraphs
    )

    # ---------------------------------------------
    # Clean headings
    # ---------------------------------------------

    cleaned_headings = clean_headings(
        article["headings"]
    )

    # ---------------------------------------------
    # Clean sections
    # ---------------------------------------------

    cleaned_sections = clean_sections(
        article["sections"]
    )

    return {

        "title": article["title"],

        "summary": cleaned_summary,

        "full_text": full_text,

        "headings": cleaned_headings,

        "sections": cleaned_sections

    }


def clean_paragraph(text: str) -> str:
    """
    Clean one Wikipedia paragraph.
    """

    # Remove citation numbers

    text = re.sub(

        r"\[\s*\d+\s*\]",

        "",

        text

    )

    # Remove IPA pronunciations

    text = re.sub(

        r"\([^)]*IPA[^)]*\)",

        "",

        text

    )

    # Collapse whitespace

    text = re.sub(

        r"\s+",

        " ",

        text

    )

    return text.strip()


def clean_headings(headings: list[str]) -> list[str]:
    """
    Remove unwanted Wikipedia headings.
    """

    ignored = {

        "Contents",
        "See also",
        "References",
        "External links",
        "Further reading",
        "Notes",
        "Bibliography"

    }

    cleaned = []

    for heading in headings:

        heading = heading.strip()

        if heading in ignored:

            continue

        cleaned.append(heading)

    return cleaned

# =====================================================
# Clean Sections
# =====================================================

def clean_sections(
    sections: list[dict]
) -> list[dict]:
    """
    Clean every parsed Wikipedia section.

    Each section keeps its heading while
    the section text is cleaned using the
    existing paragraph cleaning logic.
    """

    cleaned = []

    ignored = {

        "Contents",
        "See also",
        "References",
        "External links",
        "Further reading",
        "Notes",
        "Bibliography"

    }

    for section in sections:

        heading = section["heading"].strip()

        if heading in ignored:

            continue

        text = clean_paragraph(
            section["text"]
        )

        if not text:

            continue

        cleaned.append(

            {

                "heading": heading,

                "text": text

            }

        )

    return cleaned


# =====================================================
# Stack Overflow Cleaning
# =====================================================

def clean_stackoverflow_body(html: str) -> str:
    """
    Convert Stack Overflow HTML into readable text.
    """

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    # Remove code blocks

    for tag in soup.find_all(

        ["pre", "code"]

    ):

        tag.decompose()

    text = soup.get_text(

        separator=" "

    )

    text = re.sub(

        r"\s+",

        " ",

        text

    )

    return text.strip()


# =====================================================
# Extractive Summary
# =====================================================

def generate_stackoverflow_summary(text: str) -> str:
    """
    Generates a short extractive summary from
    a cleaned Stack Overflow question.
    """

    if not text:

        return ""

    sentences = re.split(

        r"(?<=[.!?])\s+",

        text

    )

    summary = " ".join(

        sentences[:2]

    )

    summary = summary.strip()

    if len(summary) > 300:

        summary = summary[:300].rstrip() + "..."

    return summary


# =====================================================
# Oracle Forum Cleaning (New)
# =====================================================

BOILERPLATE_PATTERNS = [
    r"^Skip to Main Content$", r"^Forums$", r"^Search$", r"^Sign In$", 
    r"^Go back$", r"^Dismiss$", r"^Announcement$", r"^For appeals, questions.*Thank you!$", 
    r"^Search Scope$", r"^All Domains$", r"^This Domain$", r"^Install App$", 
    r"^Toggle$", r"^Please sign in to comment$", r"^Post Details$", r"^Locked Post$", 
    r"^New comments cannot be posted to this locked post\.$", r"^Locked on .+$", 
    r"^Added on .+$", r"^\d[\d,]* comments?$", r"^\d[\d,]* views?$", 
    r"^\d+\s*-\s*\d+$", r"^#[\w-]+(?:,\s*#[\w-]+)*$", r"^\d+ person(?:s)? found this helpful$", 
    r"^Test Email$", r"^Share$", r"^Subscribe$", r"^Community Integrity Policy$", 
    r"^Built with love\s*using Oracle APEX$"
]
BOILERPLATE_RE = re.compile("|".join(BOILERPLATE_PATTERNS))
# Updated to allow alphanumeric usernames and flexible whitespace/newlines
REPLY_HEADER_RE = re.compile(
    r"\n(?=\s*[^\n]{1,60}\n\s*[A-Z][a-z]{2}\s+\d{1,2}\s+\d{4})"
)


def strip_oracle_boilerplate(raw_text: str) -> str:
    """Remove known navigation/announcement lines, keep everything else."""
    lines = raw_text.split("\n")
    kept = [ln for ln in lines if not BOILERPLATE_RE.match(ln.strip())]
    text = "\n".join(kept)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def clean_oracle_scrape_result(raw_text: str) -> dict:
    """
    Splits the Playwright raw text into a distinct question and replies.
    """
    cleaned = strip_oracle_boilerplate(raw_text)
    cleaned = re.sub(r"^Comments\n", "", cleaned, flags=re.MULTILINE)

    # Split the text
    chunks = REPLY_HEADER_RE.split(cleaned)
    chunks = [c.strip() for c in chunks if c.strip()]

    if not chunks:
        return {"question": "", "replies": []}

    if len(chunks) == 1:
        # If no headers were found at all, just dump everything into the question
        return {"question": chunks[0], "replies": []}

    # chunks[0] is boilerplate/title. 
    # chunks[1] is the original post. 
    # chunks[2:] are the comments.
    return {
        "question": chunks[1], 
        "replies": chunks[2:] if len(chunks) > 2 else [],
    }