"""
Scraping engine for DONNA AI.

Responsibilities:
- Perform search on dark web and surface web via meta-engines
- Fetch and extract main-page content with BeautifulSoup
- Apply anti-detection headers and lightweight randomization
- Run concurrent scraping for performance
"""

from __future__ import annotations

import random
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote_plus, urlparse

import requests
from bs4 import BeautifulSoup, Comment

from tor_manager import TORManager

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
]

DARK_WEB_ENGINES = [
    "http://juhanurmihxlp77nkq76byazcldy2hlmovfu2epvl5ankdibsot4csyd.onion/search?query={query}",
    "http://haystak5njsmn2hqkewecpaxetahtwhsbsa64jom2k22z5afxhnpxfid.onion/?q={query}",
]

CLEARNET_ENGINES = [
    "https://duckduckgo.com/html/?q={query}",
    "https://html.duckduckgo.com/html/?q={query}",
]


def _random_user_agent() -> str:
    return random.choice(USER_AGENTS)


def _headers(referer: Optional[str] = None) -> Dict[str, str]:
    h = {
        "User-Agent": _random_user_agent(),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
        "DNT": "1",
    }
    if referer:
        h["Referer"] = referer
    return h


def _normalize_url(url: str) -> Optional[str]:
    try:
        parsed = urlparse(url)
        if not parsed.scheme:
            return "http://" + url
        if parsed.scheme not in {"http", "https"}:
            return None
        return url
    except Exception:
        return None


def fetch_page(
    url: str,
    use_tor: bool,
    tor_client: Optional[TORManager],
    timeout: int = 20,
    retries: int = 3,
) -> Optional[str]:
    """Fetch a single page with retry, optional Tor, and randomized headers."""
    normalized = _normalize_url(url)
    if not normalized:
        return None

    session = requests.Session()
    session.headers.update(_headers())
    if use_tor and tor_client:
        session.proxies.update(tor_client.proxies)

    backoff = 0.7
    for attempt in range(retries):
        try:
            resp = session.get(
                normalized,
                timeout=timeout,
                allow_redirects=True,
                verify=False,
            )
            if resp.status_code in (200, 201, 203) and resp.text:
                return resp.text
            if 400 <= resp.status_code < 500:
                return None
        except requests.RequestException:
            if attempt == retries - 1:
                return None
        time.sleep(backoff + random.uniform(0, 0.5))
        backoff = min(backoff * 2, 8)
    return None


def extract_main_text(html: str) -> str:
    """Extract readable main content from HTML using structural heuristics."""
    if not html:
        return ""

    soup = BeautifulSoup(html, "html.parser")

    # Strip non-content noise
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "iframe", "noscript"]):
        try:
            tag.decompose()
        except Exception:
            continue

    for comment in soup.find_all(string=lambda t: isinstance(t, Comment)):
        comment.extract()

    # Prefer main containers if present
    candidates: List[Any] = []
    for selector in (
        "main",
        "article",
        "[role='main']",
        ".content",
        "#content",
        ".post",
        ".entry",
    ):
        try:
            node = soup.select_one(selector)
            if node:
                candidates.append(node)
        except Exception:
            continue

    if candidates:
        best = max(candidates, key=lambda n: len(n.get_text(" ", strip=True)))
        text = best.get_text(" ", strip=True)
    else:
        text = soup.get_text(" ", strip=True)

    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_search_results(
    query: str,
    use_dark: bool,
    limit: int,
    tor_client: Optional[TORManager] = None,
) -> List[Dict[str, Any]]:
    """
    Perform meta-search across dark web or surface engines and normalize results.
    """
    if not query or not isinstance(query, str):
        return []

    engines = DARK_WEB_ENGINES if use_dark else CLEARNET_ENGINES
    results: List[Dict[str, Any]] = []

    for engine in engines:
        search_url = engine.format(query=quote_plus(query))
        html = fetch_page(search_url, use_tor=use_dark, tor_client=tor_client, timeout=20)
        if not html:
            continue

        soup = BeautifulSoup(html, "html.parser")
        for a in soup.find_all("a", href=True):
            href = a["href"]
            title = a.get_text(strip=True)[:200]
            if not href or not title:
                continue
            if href.startswith("/"):
                parsed = urlparse(search_url)
                href = f"{parsed.scheme}://{parsed.netloc}{href}"
            if not href.startswith("http"):
                continue

            results.append(
                {
                    "title": title,
                    "link": href,
                    "type": "dark_web" if use_dark else "clearnet",
                    "source_engine": engine,
                }
            )

        time.sleep(0.4 + random.uniform(0.1, 0.5))

    # Deduplicate by URL
    seen = set()
    deduped: List[Dict[str, Any]] = []
    for r in results:
        link = r.get("link")
        if not link or link in seen:
            continue
        seen.add(link)
        deduped.append(r)
        if len(deduped) >= limit:
            break

    return deduped


def _scrape_single(
    entry: Dict[str, Any],
    tor_client: Optional[TORManager],
    timeout: int,
) -> Tuple[Dict[str, Any], str]:
    url = entry.get("link") or entry.get("url")
    kind = entry.get("type", "clearnet")

    if not url:
        return entry, ""

    html = fetch_page(url, use_tor=(kind == "dark_web"), tor_client=tor_client, timeout=timeout)
    if not html:
        return entry, ""

    text = extract_main_text(html)

    enriched = dict(entry)
    enriched["scraped_at"] = time.time()
    enriched["content_preview"] = text[:400]
    enriched["content_length"] = len(text)

    return enriched, text


def scrape_batch(
    entries: List[Dict[str, Any]],
    max_workers: int,
    tor_client: Optional[TORManager] = None,
) -> Tuple[Dict[str, str], List[Dict[str, Any]]]:
    """
    Concurrently scrape a batch of URLs.

    Returns:
        scraped_content: {url: normalized_text}
        sources: enriched source metadata list
    """
    if not entries:
        return {}, []

    scraped_content: Dict[str, str] = {}
    sources: List[Dict[str, Any]] = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_scrape_single, entry, tor_client, 25): entry for entry in entries
        }
        for future in as_completed(futures):
            try:
                entry, text = future.result()
                url = entry.get("link") or entry.get("url")
                if url and text and len(text) > 200:
                    scraped_content[url] = text
                    sources.append(entry)
            except Exception as exc:  # pragma: no cover - defensive
                print(f"[SCRAPER] Error scraping entry: {exc}")
                continue

    return scraped_content, sources
