"""
advanced_scraper.py
Ultimate scraping engine for DONNA AI - Best in segment
Enhanced with advanced techniques for surface, deep, and dark web
"""

from __future__ import annotations

import json
import random
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote_plus, urlparse, parse_qs, urlencode
import hashlib

import requests
from bs4 import BeautifulSoup, Comment, Tag
import urllib3

# Disable SSL warnings for development
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Extended User Agents - More realistic and diverse
USER_AGENTS = [
    # Chrome on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    # Chrome on Mac
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Chrome on Linux
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
    # Safari
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    # Edge
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
]

# Enhanced Surface Web Engines
SURFACE_WEB_ENGINES = [
    # Privacy-focused search engines
    {"url": "https://html.duckduckgo.com/html/?q={query}", "name": "DuckDuckGo HTML", "priority": 1},
    {"url": "https://duckduckgo.com/html/?q={query}", "name": "DuckDuckGo", "priority": 1},
    {"url": "https://www.startpage.com/sp/search?query={query}", "name": "Startpage", "priority": 1},
    {"url": "https://searx.org/search?q={query}", "name": "SearX", "priority": 1},
    {"url": "https://www.qwant.com/?q={query}", "name": "Qwant", "priority": 2},
    {"url": "https://www.ecosia.org/search?q={query}", "name": "Ecosia", "priority": 2},
    {"url": "https://yandex.com/search/?text={query}", "name": "Yandex", "priority": 2},
    {"url": "https://www.bing.com/search?q={query}", "name": "Bing", "priority": 3},
    # Specialized search engines
    {"url": "https://www.mojeek.com/search?q={query}", "name": "Mojeek", "priority": 2},
    {"url": "https://www.gigablast.com/search?q={query}", "name": "Gigablast", "priority": 3},
]

# Deep Web Sources - Databases, APIs, Specialized Sources
DEEP_WEB_SOURCES = [
    # Public databases and APIs
    {"type": "whois", "name": "WHOIS Database", "enabled": True},
    {"type": "dns", "name": "DNS Records", "enabled": True},
    {"type": "shodan", "name": "Shodan (if API key)", "enabled": False},
    {"type": "virustotal", "name": "VirusTotal (if API key)", "enabled": False},
    {"type": "github", "name": "GitHub Search", "enabled": True},
    {"type": "pastebin", "name": "Pastebin Search", "enabled": True},
    {"type": "archive", "name": "Archive.org", "enabled": True},
]

# Enhanced Dark Web Engines
DARK_WEB_ENGINES = [
    {"url": "http://juhanurmihxlp77nkq76byazcldy2hlmovfu2epvl5ankdibsot4csyd.onion/search?query={query}", "name": "Ahmia", "priority": 1},
    {"url": "http://haystak5njsmn2hqkewecpaxetahtwhsbsa64jom2k22z5afxhnpxfid.onion/?q={query}", "name": "Haystak", "priority": 1},
    {"url": "http://3g2upl4pq6kufc4m.onion/?q={query}", "name": "DuckDuckGo Onion", "priority": 1},
    {"url": "http://notbumpz34t6tu7y2x3x7xmtnlg7n4zgdvjjhx2y2z6z3z4z5z6z7z.onion/search?q={query}", "name": "NotEvil", "priority": 2},
    {"url": "http://torchdeedp3i2jigzjdmfpn5ttjhthh5wbmda2rr3jvqjg5p77c54dqd.onion/search?query={query}", "name": "Torch", "priority": 2},
]

# Accept Languages for better localization
ACCEPT_LANGUAGES = [
    "en-US,en;q=0.9",
    "en-GB,en;q=0.9",
    "en-US,en;q=0.8,es;q=0.6",
    "en-US,en;q=0.9,fr;q=0.7",
]


def _random_user_agent() -> str:
    """Get random user agent with weighted selection."""
    return random.choice(USER_AGENTS)


def _random_accept_language() -> str:
    """Get random accept language."""
    return random.choice(ACCEPT_LANGUAGES)


def _get_headers(referer: Optional[str] = None, additional: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Generate realistic browser headers with anti-detection."""
    headers = {
        "User-Agent": _random_user_agent(),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": _random_accept_language(),
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "DNT": "1",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none" if not referer else "same-origin",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }
    
    if referer:
        headers["Referer"] = referer
    
    if additional:
        headers.update(additional)
    
    return headers


def _random_delay(min_seconds: float = 0.5, max_seconds: float = 2.0) -> None:
    """Add random delay to mimic human behavior."""
    time.sleep(random.uniform(min_seconds, max_seconds))


def fetch_with_retry(
    url: str,
    use_tor: bool = False,
    tor_client: Optional[Any] = None,
    timeout: int = 25,
    retries: int = 3,
    session: Optional[requests.Session] = None,
) -> Optional[requests.Response]:
    """
    Advanced fetch with retry logic, session management, and anti-detection.
    """
    normalized = _normalize_url(url)
    if not normalized:
        return None
    
    # Use session if provided for connection pooling
    http_session = session or requests.Session()
    
    headers = _get_headers()
    
    proxies = None
    if use_tor and tor_client:
        try:
            proxy_url = tor_client.get_proxy_url()
            if proxy_url:
                proxies = {
                    'http': proxy_url,
                    'https': proxy_url,
                }
        except:
            pass
    
    for attempt in range(retries):
        try:
            # Random delay between retries
            if attempt > 0:
                _random_delay(1.0, 3.0)
            
            response = http_session.get(
                normalized,
                headers=headers,
                proxies=proxies,
                timeout=timeout,
                verify=False,  # For development - enable in production
                allow_redirects=True,
                stream=False,
            )
            
            # Check for rate limiting
            if response.status_code == 429:
                wait_time = int(response.headers.get('Retry-After', 5)) + random.uniform(0, 2)
                time.sleep(wait_time)
                continue
            
            # Success
            if response.status_code == 200:
                return response
            
            # Handle redirects
            if response.status_code in [301, 302, 303, 307, 308]:
                location = response.headers.get('Location')
                if location:
                    normalized = _normalize_url(location)
                    if normalized:
                        continue
            
        except requests.exceptions.Timeout:
            if attempt < retries - 1:
                continue
        except requests.exceptions.ConnectionError:
            if attempt < retries - 1:
                _random_delay(2.0, 5.0)
                continue
        except Exception as e:
            if attempt < retries - 1:
                continue
            print(f"[SCRAPER] Error fetching {normalized[:60]}: {str(e)[:100]}")
    
    return None


def _normalize_url(url: str) -> Optional[str]:
    """Normalize and validate URL."""
    try:
        parsed = urlparse(url)
        if not parsed.scheme:
            return "http://" + url
        if parsed.scheme not in {"http", "https"}:
            return None
        return url
    except Exception:
        return None


def extract_metadata(html: str, url: str) -> Dict[str, Any]:
    """
    Extract comprehensive metadata from HTML.
    """
    metadata = {
        "title": "",
        "description": "",
        "keywords": [],
        "author": "",
        "language": "en",
        "published_date": None,
        "modified_date": None,
        "og_title": "",
        "og_description": "",
        "og_image": "",
        "twitter_card": "",
        "canonical_url": "",
        "schema_type": "",
    }
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # Basic meta tags
        title_tag = soup.find('title')
        if title_tag:
            metadata["title"] = title_tag.get_text(strip=True)
        
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            metadata["description"] = meta_desc.get('content', '')
        
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keywords:
            keywords = meta_keywords.get('content', '')
            metadata["keywords"] = [k.strip() for k in keywords.split(',') if k.strip()]
        
        meta_author = soup.find('meta', attrs={'name': 'author'})
        if meta_author:
            metadata["author"] = meta_author.get('content', '')
        
        # Open Graph
        og_title = soup.find('meta', property='og:title')
        if og_title:
            metadata["og_title"] = og_title.get('content', '')
        
        og_desc = soup.find('meta', property='og:description')
        if og_desc:
            metadata["og_description"] = og_desc.get('content', '')
        
        og_image = soup.find('meta', property='og:image')
        if og_image:
            metadata["og_image"] = og_image.get('content', '')
        
        # Twitter Card
        twitter_card = soup.find('meta', attrs={'name': 'twitter:card'})
        if twitter_card:
            metadata["twitter_card"] = twitter_card.get('content', '')
        
        # Canonical URL
        canonical = soup.find('link', rel='canonical')
        if canonical:
            metadata["canonical_url"] = canonical.get('href', '')
        
        # Schema.org structured data
        schema = soup.find('script', type='application/ld+json')
        if schema:
            try:
                schema_data = json.loads(schema.string)
                if isinstance(schema_data, dict):
                    metadata["schema_type"] = schema_data.get('@type', '')
            except:
                pass
        
        # Language
        html_tag = soup.find('html')
        if html_tag:
            lang = html_tag.get('lang', 'en')
            metadata["language"] = lang.split('-')[0] if '-' in lang else lang
        
    except Exception as e:
        print(f"[METADATA] Error extracting metadata: {str(e)[:100]}")
    
    return metadata


def extract_main_content(html: str, url: str) -> Dict[str, Any]:
    """
    Advanced content extraction with multiple strategies.
    """
    content = {
        "text": "",
        "main_text": "",
        "headings": [],
        "links": [],
        "images": [],
        "code_blocks": [],
        "tables": [],
    }
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # Remove script and style elements
        for element in soup(['script', 'style', 'noscript', 'iframe', 'object', 'embed']):
            element.decompose()
        
        # Remove comments
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()
        
        # Extract headings
        for heading in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            text = heading.get_text(strip=True)
            if text:
                content["headings"].append({
                    "level": heading.name,
                    "text": text
                })
        
        # Extract main content using multiple strategies
        main_content = None
        
        # Strategy 1: Look for semantic HTML5 elements
        for tag in ['main', 'article', '[role="main"]']:
            main_content = soup.select_one(tag)
            if main_content:
                break
        
        # Strategy 2: Look for common content class names
        if not main_content:
            for class_name in ['content', 'main-content', 'post-content', 'entry-content', 'article-content']:
                main_content = soup.select_one(f'.{class_name}')
                if main_content:
                    break
        
        # Strategy 3: Find largest text block
        if not main_content:
            paragraphs = soup.find_all('p')
            if paragraphs:
                # Find container with most paragraphs
                parent = paragraphs[0].parent
                if parent:
                    main_content = parent
        
        # Strategy 4: Use body as fallback
        if not main_content:
            main_content = soup.find('body')
        
        if main_content:
            # Extract text
            text = main_content.get_text(separator=' ', strip=True)
            content["main_text"] = text
            content["text"] = text[:5000]  # Limit for storage
        
        # Extract links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if href and text:
                # Resolve relative URLs
                if href.startswith('/'):
                    parsed = urlparse(url)
                    href = f"{parsed.scheme}://{parsed.netloc}{href}"
                elif not href.startswith('http'):
                    continue
                
                content["links"].append({
                    "url": href,
                    "text": text[:100]
                })
        
        # Extract images
        for img in soup.find_all('img', src=True):
            src = img.get('src', '')
            alt = img.get('alt', '')
            if src:
                # Resolve relative URLs
                if src.startswith('/'):
                    parsed = urlparse(url)
                    src = f"{parsed.scheme}://{parsed.netloc}{src}"
                elif not src.startswith('http'):
                    continue
                
                content["images"].append({
                    "url": src,
                    "alt": alt[:200]
                })
        
        # Extract code blocks
        for code in soup.find_all(['code', 'pre']):
            text = code.get_text(strip=True)
            if text and len(text) > 20:
                content["code_blocks"].append(text[:500])
        
        # Extract tables
        for table in soup.find_all('table'):
            rows = []
            for tr in table.find_all('tr'):
                cells = [td.get_text(strip=True) for td in tr.find_all(['td', 'th'])]
                if cells:
                    rows.append(cells)
            if rows:
                content["tables"].append(rows)
        
    except Exception as e:
        print(f"[CONTENT] Error extracting content: {str(e)[:100]}")
    
    return content


def search_github(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search GitHub repositories and code.
    """
    results = []
    try:
        # GitHub search API (public, no auth required for basic searches)
        url = f"https://api.github.com/search/repositories?q={quote_plus(query)}&sort=updated&order=desc&per_page={limit}"
        
        headers = _get_headers()
        headers["Accept"] = "application/vnd.github.v3+json"
        
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            for item in data.get('items', [])[:limit]:
                results.append({
                    "title": item.get('full_name', ''),
                    "snippet": item.get('description', ''),
                    "link": item.get('html_url', ''),
                    "type": "github",
                    "source": "github",
                    "relevance_score": 0.7,  # GitHub results are generally relevant
                    "metadata": {
                        "stars": item.get('stargazers_count', 0),
                        "language": item.get('language', ''),
                        "updated": item.get('updated_at', ''),
                    }
                })
    except Exception as e:
        print(f"[GITHUB] Search error: {str(e)[:100]}")
    
    return results


def search_archive_org(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search Archive.org Wayback Machine.
    """
    results = []
    try:
        url = f"https://web.archive.org/cdx/search/cdx?url={quote_plus(query)}&output=json&limit={limit}"
        
        response = requests.get(url, headers=_get_headers(), timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 1:  # First row is headers
                for row in data[1:limit+1]:
                    if len(row) >= 3:
                        timestamp = row[1]
                        original_url = row[2]
                        archive_url = f"https://web.archive.org/web/{timestamp}/{original_url}"
                        
                        results.append({
                            "title": f"Archive: {original_url}",
                            "snippet": f"Archived on {timestamp}",
                            "link": archive_url,
                            "type": "archive",
                            "source": "archive.org",
                            "relevance_score": 0.6,
                            "metadata": {
                                "timestamp": timestamp,
                                "original_url": original_url,
                            }
                        })
    except Exception as e:
        print(f"[ARCHIVE] Search error: {str(e)[:100]}")
    
    return results


def search_deep_web(query: str, sources: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Search deep web sources (databases, APIs, specialized sources).
    """
    results = []
    
    if sources is None:
        sources = ["github", "archive"]
    
    # Search GitHub
    if "github" in sources:
        github_results = search_github(query, limit=10)
        results.extend(github_results)
        _random_delay(0.5, 1.5)
    
    # Search Archive.org
    if "archive" in sources:
        archive_results = search_archive_org(query, limit=10)
        results.extend(archive_results)
        _random_delay(0.5, 1.5)
    
    return results

