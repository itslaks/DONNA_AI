"""
advanced_scraper.py
Ultimate scraping engine for DONNA AI - Best in segment
Enhanced with advanced techniques for surface, deep, and dark web
"""

from __future__ import annotations

import json
import os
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
    {"type": "censys", "name": "Censys (if API key)", "enabled": False},
    {"type": "otx", "name": "OTX AlienVault (if API key)", "enabled": False},
    {"type": "pwnedpasswords", "name": "Pwned Passwords", "enabled": True},
    {"type": "urlscan", "name": "URLScan.io", "enabled": True},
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


def _random_delay(min_seconds: float = None, max_seconds: float = None) -> None:
    """Add random delay to mimic human behavior. Uses config values for optimal performance."""
    try:
        from python_files.config import Config
        if min_seconds is None:
            min_seconds = Config.SCRAPE_DELAY_MIN
        if max_seconds is None:
            max_seconds = Config.SCRAPE_DELAY_MAX
    except:
        # Fallback to defaults if config not available
        if min_seconds is None:
            min_seconds = 0.1
        if max_seconds is None:
            max_seconds = 0.5
    
    if min_seconds > 0:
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
        except Exception as proxy_error:
            logger.debug(f"Proxy setup failed (non-critical): {proxy_error}")
    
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
                    "type": "deep_web",
                    "source": "github",
                    "relevance_score": 0.7,  # GitHub results are generally relevant
                    "metadata": {
                        "stars": item.get('stargazers_count', 0),
                        "language": item.get('language', ''),
                        "updated": item.get('updated_at', ''),
                        "source_name": "GitHub",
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
                            "type": "deep_web",
                            "source": "archive.org",
                            "relevance_score": 0.6,
                            "metadata": {
                                "timestamp": timestamp,
                                "original_url": original_url,
                                "source_name": "Archive.org",
                            }
                        })
    except Exception as e:
        print(f"[ARCHIVE] Search error: {str(e)[:100]}")
    
    return results


def search_pastebin(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search Pastebin for pastes containing the query.
    Note: Pastebin doesn't have a public API, so we search via web scraping.
    """
    results = []
    try:
        # Pastebin search URL (may require authentication for full access)
        url = f"https://pastebin.com/search?q={quote_plus(query)}"
        response = requests.get(url, headers=_get_headers(), timeout=15)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # Look for paste links
            for link in soup.find_all('a', href=re.compile(r'/raw/[a-zA-Z0-9]+')):
                paste_id = link.get('href', '').split('/')[-1]
                paste_url = f"https://pastebin.com/{paste_id}"
                
                results.append({
                    "title": f"Pastebin: {paste_id}",
                    "snippet": f"Paste containing '{query}'",
                    "link": paste_url,
                    "type": "deep_web",
                    "source": "pastebin",
                    "relevance_score": 0.6,
                    "metadata": {"paste_id": paste_id, "source_name": "Pastebin"}
                })
                if len(results) >= limit:
                    break
    except Exception as e:
        print(f"[PASTEBIN] Search error: {str(e)[:100]}")
    
    return results


def search_whois(domain: str) -> List[Dict[str, Any]]:
    """
    Query WHOIS information for a domain.
    Uses public WHOIS services.
    """
    results = []
    try:
        # Extract domain from query if it's a URL
        domain_clean = domain.strip()
        if '://' in domain_clean:
            domain_clean = urlparse(domain_clean).netloc
        domain_clean = domain_clean.replace('www.', '')
        
        # Use whoisxmlapi.com free API (or similar)
        url = f"https://www.whoisxmlapi.com/whoisserver/WhoisService?apiKey=free&domainName={domain_clean}&outputFormat=JSON"
        response = requests.get(url, headers=_get_headers(), timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            whois_data = data.get('WhoisRecord', {})
            
            results.append({
                "title": f"WHOIS: {domain_clean}",
                "snippet": f"Registrar: {whois_data.get('registrarName', 'Unknown')}, Created: {whois_data.get('createdDate', 'Unknown')}",
                "link": f"https://www.whois.com/whois/{domain_clean}",
                "type": "deep_web",
                "source": "whois",
                "relevance_score": 0.8,
                "metadata": {
                    "domain": domain_clean,
                    "registrar": whois_data.get('registrarName', ''),
                    "created": whois_data.get('createdDate', ''),
                    "source_name": "WHOIS",
                    "expires": whois_data.get('expiresDate', ''),
                }
            })
    except Exception as e:
        print(f"[WHOIS] Query error: {str(e)[:100]}")
    
    return results


def search_dns(domain: str) -> List[Dict[str, Any]]:
    """
    Query DNS records for a domain.
    """
    results = []
    try:
        import socket
        domain_clean = domain.strip()
        if '://' in domain_clean:
            domain_clean = urlparse(domain_clean).netloc
        domain_clean = domain_clean.replace('www.', '')
        
        # Get A record
        try:
            ip = socket.gethostbyname(domain_clean)
            results.append({
                "title": f"DNS A Record: {domain_clean}",
                "snippet": f"IP Address: {ip}",
                "link": f"https://dnschecker.org/#A/{domain_clean}",
                "type": "deep_web",
                "source": "dns",
                "relevance_score": 0.7,
                "metadata": {"domain": domain_clean, "ip": ip, "record_type": "A"}
            })
        except Exception as proxy_error:
            logger.debug(f"Proxy setup failed (non-critical): {proxy_error}")
        
        # Get MX records
        try:
            mx_records = socket.getaddrinfo(domain_clean, None, socket.AF_INET)
            if mx_records:
                results.append({
                    "title": f"DNS MX Records: {domain_clean}",
                    "snippet": f"Found {len(mx_records)} MX records",
                    "link": f"https://dnschecker.org/#MX/{domain_clean}",
                    "type": "deep_web",
                    "source": "dns",
                    "relevance_score": 0.6,
                    "metadata": {"domain": domain_clean, "record_type": "MX", "source_name": "DNS"}
                })
        except Exception as proxy_error:
            logger.debug(f"Proxy setup failed (non-critical): {proxy_error}")
    except Exception as e:
        print(f"[DNS] Query error: {str(e)[:100]}")
    
    return results


def search_shodan(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search Shodan for IPs, domains, and services.
    Requires SHODAN_API_KEY in environment.
    """
    results = []
    try:
        from python_files.config import Config
        api_key = Config.SHODAN_API_KEY or os.environ.get("SHODAN_API_KEY")
        
        if not api_key:
            return results
        
        url = f"https://api.shodan.io/shodan/host/search?key={api_key}&query={quote_plus(query)}"
        response = requests.get(url, headers=_get_headers(), timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            for match in data.get('matches', [])[:limit]:
                ip = match.get('ip_str', '')
                org = match.get('org', 'Unknown')
                port = match.get('port', '')
                
                # Build comprehensive snippet
                product = match.get('product', '')
                snippet_parts = [f"Organization: {org}"]
                if port:
                    snippet_parts.append(f"Port: {port}")
                if product:
                    snippet_parts.append(f"Product: {product}")
                
                results.append({
                    "title": f"Shodan Host: {ip}",
                    "snippet": " | ".join(snippet_parts),
                    "link": f"https://www.shodan.io/host/{ip}",
                    "type": "deep_web",
                    "source": "shodan",
                    "relevance_score": 0.8,
                    "metadata": {
                        "ip": ip,
                        "port": port,
                        "org": org,
                        "product": product,
                        "source_name": "Shodan"
                    }
                })
    except Exception as e:
        print(f"[SHODAN] Search error: {str(e)[:100]}")
    
    return results


def search_virustotal(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search VirusTotal for threat intelligence.
    Requires VIRUSTOTAL_API_KEY in environment.
    """
    results = []
    try:
        from python_files.config import Config
        api_key = Config.VIRUSTOTAL_API_KEY or os.environ.get("VIRUSTOTAL_API_KEY")
        
        if not api_key:
            return results
        
        # Check if query is a domain, IP, or hash
        if re.match(r'^[a-fA-F0-9]{32,64}$', query):
            # Hash lookup
            url = f"https://www.virustotal.com/vtapi/v2/file/report?apikey={api_key}&resource={query}"
        elif re.match(r'^\d+\.\d+\.\d+\.\d+$', query) or '.' in query:
            # IP or domain lookup
            url = f"https://www.virustotal.com/vtapi/v2/ip-address/report?apikey={api_key}&ip={query}"
        else:
            return results
        
        response = requests.get(url, headers=_get_headers(), timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('response_code') == 1:
                positives = data.get('positives', 0)
                total = data.get('total', 0)
                
                # Build comprehensive snippet
                threat_level = "High" if positives > 5 else "Medium" if positives > 0 else "Low"
                snippet = f"Threat Level: {threat_level} | Detections: {positives}/{total} engines"
                if data.get('scan_date'):
                    snippet += f" | Scanned: {data.get('scan_date', '')[:10]}"
                
                results.append({
                    "title": f"VirusTotal: {query}",
                    "snippet": snippet,
                    "link": data.get('permalink', f"https://www.virustotal.com/gui/search/{query}"),
                    "type": "deep_web",
                    "source": "virustotal",
                    "relevance_score": 0.9 if positives > 0 else 0.7,
                    "metadata": {
                        "threat_level": threat_level,
                        "positives": positives,
                        "total": total,
                        "scan_date": data.get('scan_date', ''),
                    }
                })
    except Exception as e:
        print(f"[VIRUSTOTAL] Search error: {str(e)[:100]}")
    
    return results


def search_censys(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search Censys for internet-wide scanning data.
    Requires CENSYS_API_KEY in environment (Bearer token authentication).
    Updated for Censys v2 API which uses API key only.
    """
    results = []
    try:
        from python_files.config import Config
        
        # Censys now uses API key only (Bearer token)
        api_key = Config.CENSYS_API_KEY
        
        if not api_key:
            return results
        
        url = "https://search.censys.io/api/v2/hosts/search"
        headers = _get_headers()
        headers["Authorization"] = f"Bearer {api_key}"
        headers["Content-Type"] = "application/json"
        headers["Accept"] = "application/json"
        
        payload = {
            "q": query,
            "per_page": min(limit, 100)  # Censys max is 100 per page
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=20)
        
        if response.status_code == 200:
            data = response.json()
            # Handle Censys v2 API response format
            hits = data.get('result', {}).get('hits', []) or data.get('hits', []) or data.get('results', [])
            for result in hits[:limit]:
                ip = result.get('ip', '') or result.get('host', '')
                if not ip:
                    continue
                
                # Extract protocols/services
                services = result.get('services', [])
                protocols = [s.get('service_name', '') for s in services[:3] if s.get('service_name')]
                
                # Extract additional information for better display
                ports = [str(s.get('port', '')) for s in services[:5] if s.get('port')]
                location = result.get('location', {})
                country = location.get('country', '')
                city = location.get('city', '')
                
                # Build comprehensive snippet for frontend display
                snippet_parts = []
                if protocols:
                    snippet_parts.append(f"Services: {', '.join(protocols[:5])}")
                if ports:
                    snippet_parts.append(f"Ports: {', '.join(ports[:5])}")
                if country:
                    location_str = f"{city}, {country}".strip(', ') if city else country
                    snippet_parts.append(f"Location: {location_str}")
                
                snippet = ' | '.join(snippet_parts) if snippet_parts else f"Host discovered: {ip}"
                
                results.append({
                    "title": f"Censys Host: {ip}",
                    "snippet": snippet,
                    "link": f"https://search.censys.io/hosts/{ip}",
                    "type": "deep_web",
                    "source": "censys",
                    "relevance_score": 0.8,
                    "metadata": {
                        "ip": ip,
                        "protocols": protocols,
                        "ports": ports,
                        "location": location,
                        "services_count": len(services),
                        "source_name": "Censys"
                    }
                })
        elif response.status_code == 401:
            print(f"[CENSYS] Authentication failed - check API key")
        elif response.status_code == 403:
            print(f"[CENSYS] Access forbidden - check API key permissions")
        else:
            print(f"[CENSYS] API error: {response.status_code}")
    except Exception as e:
        print(f"[CENSYS] Search error: {str(e)[:100]}")
    
    return results


def search_pwned_passwords(password: str) -> List[Dict[str, Any]]:
    """
    Check Pwned Passwords API for breached passwords.
    Uses the free Pwned Passwords API (no API key required).
    """
    results = []
    try:
        # Hash the password using SHA-1
        sha1 = hashlib.sha1(password.encode()).hexdigest().upper()
        prefix = sha1[:5]
        suffix = sha1[5:]
        
        # Query the Pwned Passwords API
        url = f"https://api.pwnedpasswords.com/range/{prefix}"
        response = requests.get(url, headers=_get_headers(), timeout=15)
        
        if response.status_code == 200:
            # Check if the suffix (remaining hash) is in the response
            for line in response.text.splitlines():
                if line.startswith(suffix):
                    count = int(line.split(':')[1])
                    results.append({
                        "title": f"Pwned Passwords: Password Found",
                        "snippet": f"Password found in {count} data breaches",
                        "link": f"https://haveibeenpwned.com/Passwords",
                        "type": "deep_web",
                        "source": "pwnedpasswords",
                        "relevance_score": 0.9 if count > 0 else 0.3,
                        "metadata": {"breach_count": count, "type": "password", "source_name": "Have I Been Pwned"}
                    })
                    break
            # If password not found in breaches
            if not results:
                results.append({
                    "title": f"Pwned Passwords: Password Not Found",
                    "snippet": "Password not found in any known data breaches",
                    "link": f"https://haveibeenpwned.com/Passwords",
                    "type": "deep_web",
                    "source": "pwnedpasswords",
                    "relevance_score": 0.1,
                    "metadata": {"breach_count": 0, "type": "password", "source_name": "Have I Been Pwned"}
                })
    except Exception as e:
        print(f"[PWNED_PASSWORDS] Search error: {str(e)[:100]}")
    
    return results


def search_urlscan(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search URLScan.io for URL analysis and screenshots.
    """
    results = []
    try:
        # Check if query is a URL
        if not query.startswith(('http://', 'https://')):
            # Try to construct URL
            if '.' in query:
                query = f"https://{query}"
            else:
                return results
        
        # Submit URL for scanning
        url = "https://urlscan.io/api/v1/scan/"
        payload = {"url": query, "public": "on"}
        response = requests.post(url, json=payload, headers=_get_headers(), timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            scan_id = data.get('uuid', '')
            result_url = f"https://urlscan.io/result/{scan_id}/"
            
            results.append({
                "title": f"URLScan: {query}",
                "snippet": f"Scan submitted, ID: {scan_id}",
                "link": result_url,
                "type": "deep_web",
                "source": "urlscan",
                "relevance_score": 0.7,
                "metadata": {"scan_id": scan_id, "url": query, "source_name": "URLScan.io"}
            })
    except Exception as e:
        print(f"[URLSCAN] Search error: {str(e)[:100]}")
    
    return results


def search_otx(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Search OTX (AlienVault) for threat intelligence.
    Requires OTX_API_key in environment.
    """
    results = []
    try:
        from python_files.config import Config
        api_key = Config.OTX_API_key or os.environ.get("OTX_API_key")
        
        if not api_key:
            return results
        
        # Check if query is an IP, domain, or hash
        import re
        if re.match(r'^\d+\.\d+\.\d+\.\d+$', query):
            # IP lookup
            url = f"https://otx.alienvault.com/api/v1/indicators/IPv4/{query}/general"
        elif re.match(r'^[a-fA-F0-9]{32,64}$', query):
            # Hash lookup
            hash_type = "FileHash-SHA256" if len(query) == 64 else "FileHash-MD5" if len(query) == 32 else "FileHash-SHA1"
            url = f"https://otx.alienvault.com/api/v1/indicators/{hash_type}/{query}/general"
        elif '.' in query and not query.startswith('http'):
            # Domain lookup
            url = f"https://otx.alienvault.com/api/v1/indicators/domain/{query}/general"
        else:
            return results
        
        headers = _get_headers()
        headers["X-OTX-API-KEY"] = api_key
        
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            pulse_info = data.get("pulse_info", {})
            pulses = pulse_info.get("pulses", [])[:limit]
            pulse_count = len(pulses)
            
            if pulse_count > 0:
                # Get pulse details
                pulse_names = [p.get("name", "Unknown")[:50] for p in pulses[:3]]
                pulse_count_total = pulse_info.get("count", pulse_count)
                
                snippet = f"Threat Pulses: {pulse_count_total} | Top: {', '.join(pulse_names)}"
                pulse_ids = [p.get("id", "") for p in pulses]
                
                results.append({
                    "title": f"OTX Threat Intelligence: {query}",
                    "snippet": snippet,
                    "link": f"https://otx.alienvault.com/indicator/{query}",
                    "type": "deep_web",
                    "source": "otx",
                    "relevance_score": 0.9 if pulse_count > 5 else 0.7 if pulse_count > 0 else 0.5,
                    "metadata": {
                        "query": query,
                        "pulse_count": pulse_count_total,
                        "pulses": pulse_names,
                        "pulse_ids": pulse_ids,
                        "reputation": data.get("reputation", 0),
                        "source_name": "OTX AlienVault",
                    }
                })
        elif response.status_code == 404:
            # Not found in OTX - not an error, just no results
            pass
    except Exception as e:
        print(f"[OTX] Search error: {str(e)[:100]}")
    
    return results


def search_deep_web(query: str, sources: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    Search deep web sources (databases, APIs, specialized sources).
    """
    results = []
    
    if sources is None:
        sources = ["github", "archive", "pastebin", "pwnedpasswords", "urlscan"]
    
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
    
    # Search Pastebin
    if "pastebin" in sources:
        pastebin_results = search_pastebin(query, limit=10)
        results.extend(pastebin_results)
        _random_delay(0.5, 1.5)
    
    # Search WHOIS (if query looks like a domain)
    if "whois" in sources and ('.' in query and not query.startswith('http')):
        whois_results = search_whois(query)
        results.extend(whois_results)
        _random_delay(0.5, 1.5)
    
    # Search DNS (if query looks like a domain)
    if "dns" in sources and ('.' in query and not query.startswith('http')):
        dns_results = search_dns(query)
        results.extend(dns_results)
        _random_delay(0.5, 1.5)
    
    # Search Shodan (requires API key)
    if "shodan" in sources:
        shodan_results = search_shodan(query, limit=10)
        results.extend(shodan_results)
        _random_delay(0.5, 1.5)
    
    # Search VirusTotal (requires API key)
    if "virustotal" in sources:
        virustotal_results = search_virustotal(query, limit=10)
        results.extend(virustotal_results)
        _random_delay(0.5, 1.5)
    
    # Search Censys (requires API key)
    if "censys" in sources:
        censys_results = search_censys(query, limit=10)
        results.extend(censys_results)
        _random_delay(0.5, 1.5)
    
    # Search OTX (AlienVault) (requires API key)
    if "otx" in sources:
        otx_results = search_otx(query, limit=10)
        results.extend(otx_results)
        _random_delay(0.5, 1.5)
    
    # Search Pwned Passwords (for password checking)
    if "pwnedpasswords" in sources:
        pwned_results = search_pwned_passwords(query)
        results.extend(pwned_results)
        _random_delay(0.5, 1.5)
    
    # Search URLScan
    if "urlscan" in sources:
        urlscan_results = search_urlscan(query, limit=10)
        results.extend(urlscan_results)
        _random_delay(0.5, 1.5)
    
    return results

