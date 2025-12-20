"""
scraper.py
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

from python_files.tor_manager import TORManager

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
    "http://3g2upl4pq6kufc4m.onion/?q={query}",  # DuckDuckGo onion
]

CLEARNET_ENGINES = [
    "https://html.duckduckgo.com/html/?q={query}",
    "https://duckduckgo.com/html/?q={query}",
    "https://www.startpage.com/sp/search?query={query}",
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
        print(f"[SCRAPER] Searching: {search_url}")
        html = fetch_page(search_url, use_tor=use_dark, tor_client=tor_client, timeout=20)
        if not html:
            print(f"[SCRAPER] Failed to fetch: {search_url}")
            continue

        soup = BeautifulSoup(html, "html.parser")
        
        # Enhanced parsing for DuckDuckGo and various search engines
        # DuckDuckGo specific selectors
        ddg_selectors = [
            '.result',  # Standard result
            '.web-result',  # Web result
            '.result__body',  # Result body
            'div[data-testid="result"]',  # New DuckDuckGo structure
            'article[data-testid="result"]',  # Article results
        ]
        
        result_containers = []
        for selector in ddg_selectors:
            found = soup.select(selector)
            if found:
                result_containers = found
                break
        
        # Fallback: find all links with href
        if not result_containers:
            result_containers = soup.find_all("a", href=True)
        
        for container in result_containers[:limit * 2]:  # Get more than needed for filtering
            try:
                # Extract link and title from container
                if container.name == 'a':
                    a = container
                    href = a.get("href", "")
                    title = a.get_text(strip=True)[:200]
                else:
                    a = container.find('a', href=True)
                    if not a:
                        continue
                    href = a.get("href", "")
                    # Try to get title from heading or link text
                    title_elem = container.find(['h2', 'h3', 'h4', 'span', 'div'], class_=lambda x: x and ('title' in x.lower() or 'heading' in x.lower()))
                    if not title_elem:
                        title_elem = container.find(['h2', 'h3', 'h4']) or a
                    title = title_elem.get_text(strip=True)[:200] if title_elem else a.get_text(strip=True)[:200]
                
                if not href:
                    continue
                
                # Clean up DuckDuckGo redirect URLs
                if 'duckduckgo.com/l/?uddg=' in href:
                    try:
                        from urllib.parse import unquote, urlparse, parse_qs
                        parsed = urlparse(href)
                        if 'uddg' in parse_qs(parsed.query):
                            href = unquote(parse_qs(parsed.query)['uddg'][0])
                    except:
                        pass
                
                if not title or len(title) < 3:
                    # Try to get title from href if no title found
                    if href and href.startswith('http'):
                        title = href.split('/')[-1].replace('-', ' ').replace('_', ' ')[:200]
                    else:
                        continue
                
                # Skip navigation/internal links
                if any(skip in href.lower() for skip in ['javascript:', 'mailto:', '#', 'about:', 'void(0)']):
                    continue
                
                # Handle relative URLs
                if href.startswith("/"):
                    parsed = urlparse(search_url)
                    href = f"{parsed.scheme}://{parsed.netloc}{href}"
                
                # Skip if not HTTP(S) or onion
                if not (href.startswith("http") or href.endswith(".onion")):
                    continue
                
                # Extract snippet if available
                snippet = ""
                if container.name != 'a':
                    snippet_elem = container.select_one('.result__snippet, .snippet, [data-testid="result-snippet"]')
                    if snippet_elem:
                        snippet = snippet_elem.get_text(strip=True)[:300]
                    else:
                        # Try to get text from container excluding title
                        text_parts = []
                        for p in container.find_all(['p', 'span', 'div']):
                            text = p.get_text(strip=True)
                            if text and text != title and len(text) > 20:
                                text_parts.append(text[:200])
                                if len(' '.join(text_parts)) > 300:
                                    break
                        snippet = ' '.join(text_parts)[:300]
                
                results.append(
                    {
                        "title": title,
                        "link": href,
                        "snippet": snippet,
                        "type": "dark_web" if use_dark else "clearnet",
                        "source_engine": engine,
                    }
                )
                
                print(f"[SCRAPER] Found: {title[:50]}... -> {href[:60]}...")
                
            except Exception as e:
                print(f"[SCRAPER] Error parsing container: {e}")
                continue

        print(f"[SCRAPER] Extracted {len(results)} results from {engine}")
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
    search_id: Optional[str] = None,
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
    total = len(entries)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_scrape_single, entry, tor_client, 25): entry for entry in entries
        }
        completed = 0
        for future in as_completed(futures):
            try:
                entry, text = future.result()
                url = entry.get("link") or entry.get("url")
                if url and text and len(text) > 200:
                    scraped_content[url] = text
                    sources.append(entry)
                
                completed += 1
                # Emit progress update every few completions
                if search_id and completed % max(1, total // 5) == 0:
                    try:
                        from app import emit_search_progress
                        progress = 45 + int((completed / total) * 20)  # 45-65% range
                        emit_search_progress(search_id, {
                            'phase': 'scraping',
                            'progress': progress,
                            'message': f'Scraped {completed}/{total} sources...',
                            'status': 'running',
                            'scraped_count': completed,
                            'total_sources': total
                        })
                    except:
                        pass  # Don't fail scraping if progress emit fails
                        
            except Exception as exc:  # pragma: no cover - defensive
                print(f"[SCRAPER] Error scraping entry: {exc}")
                continue

    return scraped_content, sources
