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

import logging
import random
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote_plus, urlparse

import requests
from bs4 import BeautifulSoup, Comment

from python_files.tor_manager import TORManager

logger = logging.getLogger(__name__)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
]

# Import advanced scraper features
try:
    from python_files.advanced_scraper import (
        SURFACE_WEB_ENGINES,
        DARK_WEB_ENGINES as ADVANCED_DARK_ENGINES,
        search_deep_web,
        extract_metadata,
        extract_main_content,
        fetch_with_retry,
    )
    ADVANCED_SCRAPER_AVAILABLE = True
except ImportError:
    ADVANCED_SCRAPER_AVAILABLE = False

DARK_WEB_ENGINES = [
    "http://juhanurmihxlp77nkq76byazcldy2hlmovfu2epvl5ankdibsot4csyd.onion/search?query={query}",
    "http://haystak5njsmn2hqkewecpaxetahtwhsbsa64jom2k22z5afxhnpxfid.onion/?q={query}",
    "http://3g2upl4pq6kufc4m.onion/?q={query}",  # DuckDuckGo onion
]

CLEARNET_ENGINES = [
    "https://html.duckduckgo.com/html/?q={query}",
    "https://duckduckgo.com/html/?q={query}",
    "https://www.startpage.com/sp/search?query={query}",
    "https://searx.org/search?q={query}",
    "https://www.qwant.com/?q={query}",
    "https://www.ecosia.org/search?q={query}",
]

# Use advanced engines if available
if ADVANCED_SCRAPER_AVAILABLE:
    # Convert advanced engine format to simple URL format for compatibility
    CLEARNET_ENGINES = [eng["url"] for eng in SURFACE_WEB_ENGINES if eng.get("priority", 3) <= 2]
    DARK_WEB_ENGINES = [eng["url"] for eng in ADVANCED_DARK_ENGINES if eng.get("priority", 3) <= 2]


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
    """Fetch a single page with retry, optional Tor, and randomized headers. Uses connection pooling for performance."""
    normalized = _normalize_url(url)
    if not normalized:
        return None

    # Check cache first
    try:
        from python_files.cache_manager import get_cached_scraped_content
        cached = get_cached_scraped_content(normalized)
        if cached:
            print(f"[SCRAPER] Cache hit for: {normalized[:60]}")
            return cached
    except Exception as cache_error:
        logger.debug(f"Cache check failed (non-critical): {cache_error}")

    # Use connection pool for better performance
    try:
        from python_files.connection_pool import get_session
        session = get_session(use_tor=use_tor, tor_client=tor_client)
    except Exception as pool_error:
        logger.debug(f"Connection pool not available, using fallback: {pool_error}")
        # Fallback to regular session
        session = requests.Session()
    
    session.headers.update(_headers())
    if use_tor and tor_client and not hasattr(session, '_tor_configured'):
        session.proxies.update(tor_client.proxies)
        session._tor_configured = True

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
                # Cache the result
                try:
                    from python_files.cache_manager import cache_scraped_content
                    cache_scraped_content(normalized, resp.text)
                except Exception as cache_save_error:
                    logger.debug(f"Failed to cache content (non-critical): {cache_save_error}")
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
    """
    Extract comprehensive readable main content from HTML.
    Improved to get more text and better content extraction.
    """
    if not html:
        return ""

    soup = BeautifulSoup(html, "html.parser")

    # Strip non-content noise
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "iframe", "noscript", "form", "button"]):
        try:
            tag.decompose()
        except Exception:
            continue

    for comment in soup.find_all(string=lambda t: isinstance(t, Comment)):
        comment.extract()

    # Remove common non-content elements
    for selector in [".ad", ".advertisement", ".sidebar", ".menu", ".navigation", ".cookie", ".popup", ".modal"]:
        for elem in soup.select(selector):
            try:
                elem.decompose()
            except Exception as parse_error:
                logger.debug(f"URL parse error (non-critical): {parse_error}")

    # Prefer main content containers
    candidates: List[Any] = []
    content_selectors = [
        "main",
        "article",
        "[role='main']",
        "[role='article']",
        ".content",
        "#content",
        ".post",
        ".entry",
        ".article",
        ".post-content",
        ".entry-content",
        ".main-content",
        ".page-content",
        ".body-content",
        "section",
        ".text",
        ".body",
    ]
    
    for selector in content_selectors:
        try:
            nodes = soup.select(selector)
            candidates.extend(nodes)
        except Exception:
            continue

    # If we found content containers, extract from the largest one(s)
    if candidates:
        # Sort by text length and get the best candidates
        candidates.sort(key=lambda n: len(n.get_text(" ", strip=True)), reverse=True)
        
        # Combine top 3 candidates for comprehensive extraction
        text_parts = []
        for candidate in candidates[:3]:
            text = candidate.get_text(" ", strip=True)
            if len(text) > 100:  # Only include substantial content
                text_parts.append(text)
        
        if text_parts:
            text = " ".join(text_parts)
        else:
            # Fallback to best candidate
            text = candidates[0].get_text(" ", strip=True)
    else:
        # No specific content containers found, extract from body
        body = soup.find("body")
        if body:
            text = body.get_text(" ", strip=True)
        else:
            text = soup.get_text(" ", strip=True)

    # Clean up whitespace and normalize
    text = re.sub(r"\s+", " ", text).strip()
    
    # Remove very short lines and clean up
    lines = [line.strip() for line in text.split("\n") if len(line.strip()) > 10]
    text = " ".join(lines)
    
    # Final cleanup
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
    Uses caching and query enhancement for better performance.
    """
    if not query or not isinstance(query, str):
        return []

    # Check cache first
    try:
        from python_files.cache_manager import get_cached_search_result
        cached = get_cached_search_result(query, "dark" if use_dark else "surface")
        if cached:
            print(f"[SCRAPER] Using cached results for: {query[:50]}")
            return cached[:limit * 2]  # Return cached results
    except Exception as cache_error:
        logger.debug(f"Cache check failed (non-critical): {cache_error}")

    # Enhance query for better results
    try:
        from python_files.query_enhancer import build_search_queries, enhance_search_results
        query_variations = build_search_queries(query)
        primary_query = query_variations[0]['query']  # Use primary query
    except Exception as enhancer_error:
        logger.debug(f"Query enhancer not available: {enhancer_error}")
        primary_query = query
        query_variations = None

    engines = DARK_WEB_ENGINES if use_dark else CLEARNET_ENGINES
    results: List[Dict[str, Any]] = []
    
    # Track performance
    try:
        from python_files.performance_monitor import track_operation
        perf_tracker = track_operation("search_engines", {"query": query, "use_dark": use_dark})
        perf_tracker.__enter__()
    except Exception as perf_error:
        logger.debug(f"Performance tracker not available: {perf_error}")
        perf_tracker = None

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
                        from urllib.parse import unquote, parse_qs
                        parsed = urlparse(href)
                        if 'uddg' in parse_qs(parsed.query):
                            href = unquote(parse_qs(parsed.query)['uddg'][0])
                    except Exception as parse_error:
                        logger.debug(f"URL parse error (non-critical): {parse_error}")
                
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

                # For dark web mode, aggressively prefer real .onion services.
                # Many onion search engines leak clearnet or gateway links;
                # those hurt accuracy, so we drop them here.
                if use_dark:
                    if ".onion" not in href.lower():
                        continue
                
                # Extract snippet if available - prioritize query-relevant content
                snippet = ""
                query_lower = query.lower()
                
                if container.name != 'a':
                    snippet_elem = container.select_one('.result__snippet, .snippet, [data-testid="result-snippet"]')
                    if snippet_elem:
                        snippet = snippet_elem.get_text(strip=True)[:400]  # Increased length
                    else:
                        # Try to get text from container excluding title
                        text_parts = []
                        for p in container.find_all(['p', 'span', 'div']):
                            text = p.get_text(strip=True)
                            if text and text != title and len(text) > 20:
                                # Prioritize text that contains query terms
                                text_lower = text.lower()
                                if any(term in text_lower for term in query_lower.split() if len(term) > 2):
                                    text_parts.insert(0, text[:250])  # Put relevant text first
                                else:
                                    text_parts.append(text[:200])
                                if len(' '.join(text_parts)) > 400:
                                    break
                        snippet = ' '.join(text_parts)[:400]
                
                # Filter out clearly irrelevant pages
                irrelevant_patterns = [
                    '/search?', '/results?', '/?q=', '?query=', 
                    '/settings', '/privacy', '/terms', '/about',
                    '/login', '/signup', '/register', '/contact'
                ]
                
                # Skip if URL looks like a navigation/search page and snippet is empty or very short
                if any(pattern in href.lower() for pattern in irrelevant_patterns):
                    if len(snippet) < 50 and not any(term in title.lower() for term in query_lower.split() if len(term) > 2):
                        continue  # Skip this result
                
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
        time.sleep(0.3 + random.uniform(0.1, 0.3))  # Reduced delay for better performance

    # Finish performance tracking
    if perf_tracker:
        try:
            perf_tracker.__exit__(None, None, None)
        except Exception as perf_error:
            logger.debug(f"Performance tracker cleanup error (non-critical): {perf_error}")

    # Enhance results with query-specific scoring
    try:
        from python_files.query_enhancer import enhance_search_results
        results = enhance_search_results(query, results)
    except Exception as cache_error:
        logger.debug(f"Cache check failed (non-critical): {cache_error}")

    # Deduplicate by URL
    seen = set()
    deduped: List[Dict[str, Any]] = []
    for r in results:
        link = r.get("link")
        if not link or link in seen:
            continue
        seen.add(link)
        deduped.append(r)
        # Get more results than limit for better filtering later
        if len(deduped) >= limit * 2:
            break

    # Cache results
    try:
        from python_files.cache_manager import cache_search_result
        cache_search_result(query, "dark" if use_dark else "surface", deduped)
    except Exception as cache_error:
        logger.debug(f"Cache check failed (non-critical): {cache_error}")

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

    # Track scraping performance
    try:
        from python_files.performance_monitor import track_operation
        with track_operation("scrape_single", {"url": url[:60]}):
            html = fetch_page(url, use_tor=(kind == "dark_web"), tor_client=tor_client, timeout=timeout)
    except Exception as perf_error:
        logger.debug(f"Performance tracking failed, continuing without: {perf_error}")
        html = fetch_page(url, use_tor=(kind == "dark_web"), tor_client=tor_client, timeout=timeout)
    
    if not html:
        return entry, ""

    # Try advanced content extraction if available
    try:
        from python_files.advanced_scraper import extract_main_content
        enhanced_content = extract_main_content(html, url)
        if enhanced_content.get('main_text'):
            text = enhanced_content['main_text']
        else:
            text = extract_main_text(html)
    except ImportError:
        # Fallback to basic extraction
        text = extract_main_text(html)
    
    # If text is too short, try to get more content
    if len(text) < 200:
        # Try to extract from paragraphs directly
        soup = BeautifulSoup(html, "html.parser")
        paragraphs = soup.find_all(['p', 'div', 'section'])
        para_texts = []
        for p in paragraphs:
            p_text = p.get_text(strip=True)
            if len(p_text) > 50:  # Only substantial paragraphs
                para_texts.append(p_text)
        if para_texts:
            text = " ".join(para_texts[:20])  # Get up to 20 paragraphs
            text = re.sub(r"\s+", " ", text).strip()

    enriched = dict(entry)
    enriched["scraped_at"] = time.time()
    enriched["content_preview"] = text[:500]  # Increased preview length
    enriched["content_length"] = len(text)
    
    # Add relevance info if available
    if "relevance_score" in entry:
        enriched["relevance_score"] = entry["relevance_score"]

    return enriched, text


def scrape_batch(
    entries: List[Dict[str, Any]],
    max_workers: int,
    tor_client: Optional[TORManager] = None,
    search_id: Optional[str] = None,
) -> Tuple[Dict[str, str], List[Dict[str, Any]]]:
    """
    Concurrently scrape a batch of URLs.
    Enhanced with performance monitoring and optimized parallel processing.

    Returns:
        scraped_content: {url: normalized_text}
        sources: enriched source metadata list
    """
    if not entries:
        return {}, []

    # Track scraping performance
    try:
        from python_files.performance_monitor import track_operation
        perf_tracker = track_operation("scrape_batch", {"count": len(entries), "max_workers": max_workers})
        perf_tracker.__enter__()
    except Exception as perf_error:
        logger.debug(f"Performance tracker not available: {perf_error}")
        perf_tracker = None

    scraped_content: Dict[str, str] = {}
    sources: List[Dict[str, Any]] = []
    total = len(entries)

    # Optimize worker count based on entries and config
    try:
        from python_files.config import Config
        max_configured_workers = Config.MAX_CONCURRENT_WORKERS
        request_timeout = Config.REQUEST_TIMEOUT_SECONDS
    except:
        max_configured_workers = 32
        request_timeout = 20
    
    # Use config value or provided max_workers, whichever is higher (up to reasonable limit)
    optimal_workers = min(max(max_workers, max_configured_workers), total, 50)  # Increased cap for better performance

    with ThreadPoolExecutor(max_workers=optimal_workers) as executor:
        futures = {
            executor.submit(_scrape_single, entry, tor_client, request_timeout): entry for entry in entries
        }
        completed = 0
        for future in as_completed(futures):
            try:
                entry, text = future.result()
                url = entry.get("link") or entry.get("url")
                # Keep shorter pages as well – many breach pastes and small profiles
                # are under 200 characters but still contain valuable identifiers.
                if url and text and len(text) > 80:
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
                    except Exception as emit_error:
                        logger.debug(f"Progress emit failed (non-critical): {emit_error}")
                        
            except Exception as exc:  # pragma: no cover - defensive
                print(f"[SCRAPER] Error scraping entry: {exc}")
                continue

    # Finish performance tracking
    if perf_tracker:
        try:
            perf_tracker.__exit__(None, None, None)
        except Exception as perf_error:
            logger.debug(f"Performance tracker cleanup error (non-critical): {perf_error}")

    return scraped_content, sources


def search_google_fallback(query: str, limit: int = 10) -> Tuple[List[Dict[str, Any]], Dict[str, str]]:
    """
    Last resort fallback: Search Google directly and extract content.
    Used when all other search methods fail or return no results.
    
    Returns:
        results: List of search results with metadata
        scraped_content: Dictionary of URL -> extracted text content
    """
    import time
    from urllib.parse import quote_plus
    
    results: List[Dict[str, Any]] = []
    scraped_content: Dict[str, str] = {}
    
    try:
        # Use DuckDuckGo as a Google alternative (more reliable for scraping)
        search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        
        print(f"[GOOGLE_FALLBACK] Searching for: {query}")
        html = fetch_page(search_url, use_tor=False, tor_client=None, timeout=30)
        
        if not html:
            print("[GOOGLE_FALLBACK] Failed to fetch search results")
            return results, scraped_content
        
        soup = BeautifulSoup(html, "html.parser")
        
        # Try multiple selectors for DuckDuckGo results
        selectors = [
            '.result',
            '.web-result',
            '.result__body',
            'div[data-testid="result"]',
            'article[data-testid="result"]',
        ]
        
        result_containers = []
        for selector in selectors:
            found = soup.select(selector)
            if found:
                result_containers = found
                break
        
        # Fallback: find all links
        if not result_containers:
            result_containers = soup.find_all("a", href=True)
        
        for container in result_containers[:limit * 2]:
            try:
                # Extract title
                title_elem = container.select_one('.result__title, .result__a, h2, a')
                if not title_elem:
                    continue
                
                title = title_elem.get_text(strip=True)
                if not title or len(title) < 5:
                    continue
                
                # Extract URL
                href = container.get('href') or title_elem.get('href', '')
                if not href:
                    # Try to find href in nested links
                    link_elem = container.find('a', href=True)
                    if link_elem:
                        href = link_elem.get('href', '')
                
                if not href or any(skip in href.lower() for skip in ['javascript:', 'mailto:', '#', 'about:']):
                    continue
                
                # Handle DuckDuckGo redirect URLs
                if 'uddg=' in href:
                    try:
                        from urllib.parse import unquote, parse_qs
                        parsed = urlparse(href)
                        if 'uddg' in parse_qs(parsed.query):
                            href = unquote(parse_qs(parsed.query)['uddg'][0])
                    except Exception as parse_error:
                        logger.debug(f"URL parse error (non-critical): {parse_error}")
                
                # Skip if not HTTP(S)
                if not href.startswith("http"):
                    continue
                
                # Extract snippet
                snippet = ""
                snippet_elem = container.select_one('.result__snippet, .snippet, [data-testid="result-snippet"]')
                if snippet_elem:
                    snippet = snippet_elem.get_text(strip=True)[:300]
                else:
                    # Get text from container
                    text_parts = []
                    for p in container.find_all(['p', 'span', 'div']):
                        text = p.get_text(strip=True)
                        if text and text != title and len(text) > 20:
                            text_parts.append(text[:200])
                            if len(' '.join(text_parts)) > 300:
                                break
                    snippet = ' '.join(text_parts)[:300]
                
                result = {
                    "title": title[:200],
                    "link": href,
                    "snippet": snippet,
                    "type": "clearnet",
                    "source_engine": "google_fallback",
                }
                
                results.append(result)
                
                # Try to scrape the actual page content
                try:
                    page_html = fetch_page(href, use_tor=False, tor_client=None, timeout=15)
                    if page_html:
                        page_text = extract_main_text(page_html)
                        if page_text and len(page_text) > 200:
                            scraped_content[href] = page_text
                except Exception as cache_save_error:
                    logger.debug(f"Failed to cache content (non-critical): {cache_save_error}")  # Continue even if scraping fails
                
                if len(results) >= limit:
                    break
                    
            except Exception as e:
                print(f"[GOOGLE_FALLBACK] Error parsing result: {e}")
                continue
        
        print(f"[GOOGLE_FALLBACK] Found {len(results)} results, scraped {len(scraped_content)} pages")
        return results[:limit], scraped_content
        
    except Exception as e:
        print(f"[GOOGLE_FALLBACK] Error during Google fallback search: {e}")
        return results, scraped_content