"""
scraper.py

Responsible for interacting with external sources.

Phase 2 + Oracle Update

This module now supports:

1. Searching Wikipedia and returning the top 5 results.
2. Downloading the HTML of a selected Wikipedia article.
3. Searching Oracle Forums for discussions (Sync approach).
4. Scraping detailed Oracle community thread text (Sync approach).
5. Searching Oracle via SerpAPI & Scraping via Playwright (New Async Approach).
"""

import os
import time
import requests
import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"

HEADERS = {
    "User-Agent": "InfoByte/1.0 (Educational Project)"
}

SERPAPI_KEY = os.environ.get("SERPAPI_KEY")
FORUM_DOMAINS = ["community.oracle.com", "forums.oracle.com"]
MAX_RETRIES = 3
BACKOFF_SECONDS = 3


# --------------------------------------------------------
# Search Wikipedia
# --------------------------------------------------------

def search_wikipedia(query: str):
    """
    Search Wikipedia.
    Returns the top 5 search results.
    """

    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": 5,
        "format": "json"
    }

    response = requests.get(
        WIKIPEDIA_API,
        params=params,
        headers=HEADERS,
        timeout=10
    )

    response.raise_for_status()
    data = response.json()
    results = data["query"]["search"]

    if not results:
        return None

    search_results = []

    for article in results:
        title = article["title"]
        pageid = article["pageid"]
        snippet = article["snippet"]
        
        snippet = re.sub(r"<.*?>", "", snippet)
        url = "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")

        search_results.append({
            "title": title,
            "pageid": pageid,
            "snippet": snippet,
            "url": url
        })

    return search_results


# --------------------------------------------------------
# Download Article HTML
# --------------------------------------------------------

def download_article(url: str):
    """
    Download a Wikipedia article.
    Returns the raw HTML.
    """
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=10
    )
    response.raise_for_status()
    return response.text


# --------------------------------------------------------
# Oracle Forums Scraping (Legacy Sync Approach)
# --------------------------------------------------------

def search_oracle_forums(query: str) -> list[str]:
    """
    Searches Oracle Forums using a Google site search bypass.
    """
    search_url = f"https://www.google.com/search?q=site:forums.oracle.com+{query}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        urls = []
        
        for a in soup.find_all('a', href=True):
            href = a['href']
            
            if "/url?q=" in href:
                href = href.split("/url?q=")[1].split("&")[0]
                
            if "forums.oracle.com" in href and "category" not in href:
                urls.append(href)
        
        seen = set()
        unique_urls = []
        for u in urls:
            if u not in seen:
                unique_urls.append(u)
                seen.add(u)
                
        return unique_urls[:5]
        
    except Exception as e:
        print(f"Oracle search bypass failed: {e}")
        return []


def scrape_oracle_thread(url: str) -> dict:
    """
    Navigates into a specific Oracle thread URL and parses the full conversation text.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        
        title_el = soup.select_one("h1.u-Title")
        title = title_el.text.strip() if title_el else "Oracle Discussion"

        question_el = soup.select_one(".c-Post-body") or soup.select_one(".lia-message-body-content")
        question_body = question_el.text.strip() if question_el else ""

        replies = []
        
        for reply_node in soup.select(".c-Comment") or soup.select(".lia-message-view-reply"):
            author_el = reply_node.select_one(".c-Post-author")
            body_el = reply_node.select_one(".c-Post-body") or reply_node.select_one(".lia-message-body-content")
            
            if body_el:
                is_solved = bool(reply_node.select_one(".is-accepted") or reply_node.select_one(".lia-accepted-solution-tag"))
                replies.append({
                    "author": author_el.text.strip() if author_el else "Oracle User",
                    "body": body_el.text.strip(),
                    "is_accepted_solution": is_solved
                })
        
        return {
            "title": title,
            "url": url,
            "question_body": question_body,
            "replies": replies
        }
    except Exception:
        return {}


# --------------------------------------------------------
# Oracle Forums Scraping (New SerpAPI + Async Playwright)
# --------------------------------------------------------

def find_oracle_forum_url(error_code: str) -> str | None:
    """
    Call SerpAPI with retry/backoff to locate the forum thread.
    """
    if not SERPAPI_KEY:
        raise RuntimeError("SERPAPI_KEY environment variable is not set.")

    query = f"{error_code} oracle forum"
    last_err = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(
                "https://serpapi.com/search",
                params={"engine": "google", "q": query, "num": 5, "api_key": SERPAPI_KEY},
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()
            if "error" in data:
                raise RuntimeError(f"SerpAPI error: {data['error']}")
            
            results = data.get("organic_results", [])
            if not results:
                return None
            
            top_link = results[0].get("link", "")
            if any(domain in top_link for domain in FORUM_DOMAINS):
                return top_link
            return top_link or None

        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_err = e
            if attempt < MAX_RETRIES:
                time.sleep(BACKOFF_SECONDS * (2 ** (attempt - 1)))
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(f"SerpAPI HTTP error: {e}") from e

    raise RuntimeError(f"SerpAPI request failed after {MAX_RETRIES} attempts: {last_err!r}")


async def scrape_oracle_thread_playwright(url: str) -> dict:
    """
    Renders the Oracle forum page with Playwright and extracts title + post text asynchronously.
    """
    DOM_WALK_JS = """
        (el) => {
            function isBlockish(node) {
                try {
                    const d = window.getComputedStyle(node).display;
                    return d === 'block' || d === 'list-item' || d === 'flex' || d.startsWith('table');
                } catch (e) { return false; }
            }
            function walk(node) {
                if (node.nodeType === Node.TEXT_NODE) return node.textContent;
                if (node.nodeType !== Node.ELEMENT_NODE) return '';
                const tag = node.tagName.toLowerCase();
                if (tag === 'br') return '\\n';
                if (tag === 'script' || tag === 'style') return '';
                let text = '';
                for (const child of node.childNodes) { text += walk(child); }
                if (isBlockish(node)) text += '\\n';
                return text;
            }
            return walk(el);
        }
    """

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"
        )
        await page.goto(url, wait_until="load", timeout=30000)

        try:
            await page.wait_for_selector(
                "[class*='message-body'], [class*='MessageBody'], [class*='post-content'], article, main",
                timeout=10000,
            )
        except Exception:
            pass
        
        await page.wait_for_timeout(2000)

        await page.evaluate("""
            () => {
                const junkSelector = ['nav', 'header', 'footer', 'aside', '[role="navigation"]', '[role="banner"]', '[role="contentinfo"]'].join(', ');
                document.querySelectorAll(junkSelector).forEach(el => el.remove());
            }
        """)

        title = await page.title()
        candidate_selectors = ["[class*='message-body']", "[class*='MessageBody']", "[class*='post-content']", "main", "article"]
        posts = []

        for sel in candidate_selectors:
            elements = await page.query_selector_all(sel)
            if elements:
                extracted = []
                for el in elements:
                    text = await el.evaluate(DOM_WALK_JS)
                    extracted.append(text.strip())
                posts = [t for t in extracted if t]
                break

        if not posts:
            body = await page.query_selector("body")
            if body:
                text = await body.evaluate(DOM_WALK_JS)
                posts = [text.strip()]

        await browser.close()

    posts = [re.sub(r"\n{3,}", "\n\n", p) for p in posts]
    return {"url": url, "title": title, "posts": posts}