"""
parser.py

Responsible for parsing raw Wikipedia HTML and
extracting structured article information.

Responsibilities

1. Extract article title
2. Extract introductory summary
3. Extract ALL article paragraphs
4. Extract section headings
"""

from bs4 import BeautifulSoup


# =====================================================
# Main Parser
# =====================================================

def parse_article(html: str) -> dict:
    """
    Parse a Wikipedia article.

   Returns
   {
    title,
    summary,
    paragraphs,
    headings,
    sections
    }
    """

    soup = BeautifulSoup(html, "html.parser")

    title = extract_title(soup)

    summary = extract_summary(soup)

    paragraphs = extract_all_paragraphs(soup)

    headings = extract_headings(soup)
    sections = extract_sections(soup)

    return {

    "title": title,

    "summary": summary,

    "paragraphs": paragraphs,

    "headings": headings,

    "sections": sections

    }

# =====================================================
# Title
# =====================================================

def extract_title(soup: BeautifulSoup) -> str:
    """
    Extract article title.
    """

    title = soup.find("h1")

    if title:

        return title.get_text(strip=True)

    return "No Title Found"


# =====================================================
# Introduction Summary
# =====================================================

def extract_summary(soup: BeautifulSoup) -> list[str]:
    """
    Extract the first three meaningful
    introductory paragraphs.
    """

    summary = []

    for paragraph in soup.find_all("p"):

        text = paragraph.get_text(
            " ",
            strip=True
        )

        if len(text) < 40:

            continue

        summary.append(text)

        if len(summary) == 3:

            break

    return summary


# =====================================================
# Complete Article
# =====================================================

def extract_all_paragraphs(soup: BeautifulSoup) -> list[str]:
    """
    Extract every meaningful paragraph
    from the Wikipedia article.

    This is used by the AI summarizer.
    """

    paragraphs = []

    for paragraph in soup.find_all("p"):

        text = paragraph.get_text(
            " ",
            strip=True
        )

        if len(text) < 40:

            continue

        paragraphs.append(text)

    return paragraphs


# =====================================================
# Headings
# =====================================================

def extract_headings(soup: BeautifulSoup) -> list[str]:
    """
    Extract all major Wikipedia section headings.
    """

    headings = []

    for heading in soup.find_all("h2"):

        text = heading.get_text(
            " ",
            strip=True
        )

        if not text:

            continue

        text = text.replace(
            "[edit]",
            ""
        ).strip()

        headings.append(text)

    return headings

# =====================================================
# Sections
# =====================================================

# =====================================================
# Sections
# =====================================================

def extract_sections(soup: BeautifulSoup) -> list[dict]:
    """
    Extract the article as logical sections.

    Returns

    [
        {
            "heading": "...",
            "text": "..."
        }
    ]

    Uses recursive traversal so it works with the
    latest Wikipedia HTML structure.
    """

    sections = []

    content = soup.find(
        "div",
        class_="mw-parser-output"
    )

    if content is None:
        return sections

    current_heading = "Introduction"

    current_text = []

    # -------------------------------------------------
    # Traverse all headings and paragraphs recursively
    # -------------------------------------------------

    for element in content.find_all(["h2", "p"]):

        # ---------------------------------------------
        # Paragraph
        # ---------------------------------------------

        if element.name == "p":

            text = element.get_text(
                " ",
                strip=True
            )

            if len(text) < 40:
                continue

            current_text.append(text)

        # ---------------------------------------------
        # New Section
        # ---------------------------------------------

        elif element.name == "h2":

            # Save previous section
            if current_text:

                sections.append(
                    {
                        "heading": current_heading,
                        "text": "\n\n".join(current_text)
                    }
                )

            # Read heading text
            span = element.find(
                "span",
                class_="mw-headline"
            )

            if span:

                current_heading = span.get_text(
                    strip=True
                )

            else:

                current_heading = element.get_text(
                    " ",
                    strip=True
                )

            current_heading = (
                current_heading
                .replace("[edit]", "")
                .strip()
            )

            current_text = []

    # -------------------------------------------------
    # Save final section
    # -------------------------------------------------

    if current_text:

        sections.append(
            {
                "heading": current_heading,
                "text": "\n\n".join(current_text)
            }
        )

    return sections 