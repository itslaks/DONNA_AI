"""
data_processor.py
Data processing and intelligence extraction layer.

Responsibilities:
- Entity recognition and extraction (emails, IPs, domains, hashes, etc.)
- Pattern detection and simple heuristics
- Data validation and sanitization
- Confidence scoring helpers
"""

import json
import re
import logging
from collections import Counter
from typing import Any, Dict, Iterable, List, Tuple

logger = logging.getLogger(__name__)


# Enhanced entity extraction patterns
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
IPV4_RE = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
)
IPV6_RE = re.compile(
    r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b|"
    r"\b::1\b|"
    r"\b(?:[0-9a-fA-F]{1,4}:)*::(?:[0-9a-fA-F]{1,4}:)*[0-9a-fA-F]{1,4}\b"
)
DOMAIN_RE = re.compile(r"\b[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*\.[a-zA-Z]{2,}\b")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{32,64}\b")
# Additional patterns
MAC_ADDRESS_RE = re.compile(r"\b([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})\b")
BITCOIN_ADDRESS_RE = re.compile(r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b")
ETHEREUM_ADDRESS_RE = re.compile(r"\b0x[a-fA-F0-9]{40}\b")
CREDIT_CARD_RE = re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")
PHONE_RE = re.compile(r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b')
SSN_RE = re.compile(r'\b\d{3}-\d{2}-\d{4}\b')
UUID_RE = re.compile(r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b')


def _iter_text(chunks: Dict[str, str]) -> Iterable[Tuple[str, str]]:
    for key, text in chunks.items():
        if not isinstance(text, str):
            continue
        yield key, text


def extract_entities(scraped_content: Dict[str, str]) -> Dict[str, Any]:
    """
    Extract common OSINT entities from scraped text.
    Enhanced with caching and advanced patterns.
    """
    # Generate content hash for caching
    import hashlib
    content_str = json.dumps(sorted(scraped_content.items()), default=str)
    content_hash = hashlib.md5(content_str.encode()).hexdigest()
    
    # Check cache
    try:
        from python_files.cache_manager import get_cached_entities, cache_entities
        cached = get_cached_entities(content_hash)
        if cached:
            return cached
    except Exception as cache_error:
        logger.debug(f"Entity cache check failed (non-critical): {cache_error}")
    
    emails: List[str] = []
    ips: List[str] = []
    domains: List[str] = []
    hashes: List[str] = []
    urls: List[str] = []
    mac_addresses: List[str] = []
    bitcoin_addresses: List[str] = []
    ethereum_addresses: List[str] = []
    uuids: List[str] = []
    
    # Enhanced patterns (already defined at module level)
    URL_RE = re.compile(r'https?://[^\s<>"{}|\\^`\[\]]+', re.IGNORECASE)

    for _, text in _iter_text(scraped_content):
        emails.extend(EMAIL_RE.findall(text))
        ips.extend(IPV4_RE.findall(text))
        ips.extend(IPV6_RE.findall(text))  # Add IPv6
        domains.extend(DOMAIN_RE.findall(text))
        hashes.extend(HASH_RE.findall(text))
        urls.extend(URL_RE.findall(text))
        # Additional entity types
        mac_addresses.extend(MAC_ADDRESS_RE.findall(text))
        bitcoin_addresses.extend(BITCOIN_ADDRESS_RE.findall(text))
        ethereum_addresses.extend(ETHEREUM_ADDRESS_RE.findall(text))
        uuids.extend(UUID_RE.findall(text))

    # Clean and deduplicate
    entities = {
        "emails": sorted(set(emails)),
        "ips": sorted(set(ips)),
        "domains": sorted(set(domains)),
        "hashes": sorted(set(hashes)),
        "urls": sorted(set(urls)),
        "mac_addresses": sorted(set(mac_addresses)),
        "bitcoin_addresses": sorted(set(bitcoin_addresses)),
        "ethereum_addresses": sorted(set(ethereum_addresses)),
        "uuids": sorted(set(uuids)),
    }
    
    # Filter out false positives
    entities["emails"] = [e for e in entities["emails"] if not any(
        skip in e.lower() for skip in ['example.com', 'test@', 'noreply', 'no-reply']
    )]
    
    entities["domains"] = [d for d in entities["domains"] if not any(
        skip in d.lower() for skip in ['example.com', 'localhost', '127.0.0.1']
    )]
    
    entities["summary"] = {
        "emails": len(entities["emails"]),
        "ips": len(entities["ips"]),
        "domains": len(entities["domains"]),
        "hashes": len(entities["hashes"]),
        "urls": len(entities.get("urls", [])),
        "mac_addresses": len(entities.get("mac_addresses", [])),
        "bitcoin_addresses": len(entities.get("bitcoin_addresses", [])),
        "ethereum_addresses": len(entities.get("ethereum_addresses", [])),
        "uuids": len(entities.get("uuids", [])),
    }
    
    # Cache results
    try:
        from python_files.cache_manager import cache_entities
        cache_entities(content_hash, entities)
    except Exception as cache_error:
        logger.debug(f"Entity cache write failed (non-critical): {cache_error}")
    
    return entities


def calculate_relevance_score(result: Dict[str, Any], query: str) -> float:
    """
    Calculate relevance score for a search result based on query terms.
    Returns a score between 0.0 and 1.0, where 1.0 is most relevant.

    This function has been tuned so that **dark web (.onion) results** get
    better quality-based scoring rather than being drowned by low–signal hits.
    """
    if not query:
        return 0.5  # Default score if no query

    query_lower = query.lower().strip()
    # For single-word queries, use the whole word; for multi-word, split
    if len(query_lower.split()) == 1:
        query_terms = [query_lower]  # Use full query as single term
    else:
        query_terms = [term.strip() for term in query_lower.split() if len(term.strip()) > 2]

    if not query_terms:
        return 0.5

    title = (result.get("title") or "").lower()
    snippet = (result.get("snippet") or result.get("description") or "").lower()
    link = (result.get("link") or "").lower()
    url = link
    result_type = (result.get("type") or "").lower()

    # Combine all text for matching
    combined_text = f"{title} {snippet} {url}"

    # Calculate term matches
    term_matches = 0
    exact_match = False
    partial_matches = 0

    # Check for exact query match (highest priority)
    if query_lower in combined_text:
        exact_match = True
        term_matches = len(query_terms)
    else:
        # Count how many query terms appear (exact or partial)
        for term in query_terms:
            if term in combined_text:
                term_matches += 1
            # Also check for partial matches (for compound words)
            elif len(term) > 4:
                # Check if query term is part of words in the text
                words = combined_text.split()
                for word in words:
                    if term in word or word in term:
                        partial_matches += 0.5
                        break

    # Base score
    if exact_match:
        base_score = 0.85  # High score for exact match
    elif term_matches > 0:
        # Better scoring for partial matches
        match_ratio = (term_matches + partial_matches) / len(query_terms)
        base_score = 0.4 + (match_ratio * 0.4)  # Range: 0.4 to 0.8
    else:
        # Even if no direct match, give some score if query is in URL or title
        if query_lower in title or query_lower in url:
            base_score = 0.35
        else:
            base_score = 0.2  # Minimum score for any result

    # Bonus for title matches (title is more important)
    title_matches = sum(1 for term in query_terms if term in title)
    if title_matches > 0:
        base_score += min(0.25, (title_matches / len(query_terms)) * 0.3)

    # Bonus for URL matches
    url_matches = sum(1 for term in query_terms if term in url)
    if url_matches > 0:
        base_score += min(0.15, (url_matches / len(query_terms)) * 0.2)

    # Bonus for snippet matches (content relevance)
    snippet_matches = sum(1 for term in query_terms if term in snippet)
    if snippet_matches > 0:
        base_score += min(0.1, (snippet_matches / len(query_terms)) * 0.15)

    # Penalty for common non-relevant clearnet domains (search engines, socials)
    non_relevant_domains = [
        'startpage.com', 'duckduckgo.com', 'google.com', 'bing.com',
        'wikipedia.org/wiki', 'facebook.com', 'twitter.com', 'linkedin.com',
        'youtube.com', 'reddit.com', 'pinterest.com', 'instagram.com'
    ]
    for domain in non_relevant_domains:
        if domain in url and not any(term in url for term in query_terms):
            base_score *= 0.5  # Less aggressive penalty (was 0.3)
            break

    # Reduced penalty for short snippets (they might still be relevant)
    if len(snippet) < 20:
        base_score *= 0.7  # Less aggressive penalty (was 0.5)

    # --- Dark web–specific tuning -----------------------------------------
    if result_type == "dark_web" or ".onion" in url:
        # Promote genuine onion services
        base_score += 0.1

        # Longer snippets/content usually indicate real pages, not directory listings
        if len(snippet) > 200:
            base_score += 0.1
        elif len(snippet) < 60:
            base_score *= 0.8  # Down-rank ultra-short, low-signal results

        # Extra bonus if query terms appear in the onion URL itself
        onion_host = url.split("/", 3)[2] if "//" in url else url
        if any(term in onion_host for term in query_terms if len(term) > 3):
            base_score += 0.1

    # Ensure score is between 0.0 and 1.0
    return max(0.0, min(1.0, base_score))


def normalize_results(results: List[Dict[str, Any]], query: str = "") -> List[Dict[str, Any]]:
    """
    Normalize and deduplicate search results.
    Optionally filter by relevance if query is provided.
    """
    seen_links = set()
    normalized: List[Dict[str, Any]] = []

    for r in results:
        link = (r.get("link") or "").strip()
        if not link or link in seen_links:
            continue
        seen_links.add(link)
        
        # Calculate relevance score (use ML if enabled, otherwise rule-based)
        if query:
            try:
                from python_files.ml_relevance import calculate_ml_relevance
                relevance = calculate_ml_relevance(r, query)
            except Exception:
                # Fallback to rule-based if ML fails
                relevance = calculate_relevance_score(r, query)
        else:
            relevance = 0.5
        
        normalized.append(
            {
                "title": r.get("title") or "",
                "snippet": r.get("snippet") or r.get("description") or "",
                "link": link,
                "type": r.get("type") or "unknown",
                "source": r.get("source") or "",
                "relevance_score": relevance,
            }
        )
    
    # Sort by relevance score (highest first)
    if query:
        normalized.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
    
    return normalized


def aggregate_statistics(
    results: List[Dict[str, Any]],
    scraped_content: Dict[str, str],
    entities: Dict[str, Any],
) -> Dict[str, Any]:
    """Compute high-level statistics for UI and AI prompts."""
    types = Counter(r.get("type") or "unknown" for r in results)

    total_tokens = 0
    for _, text in _iter_text(scraped_content):
        total_tokens += len(text.split())

    stats = {
        "results_total": len(results),
        "results_by_type": dict(types),
        "scraped_sources_total": len(scraped_content),
        "approx_total_tokens": total_tokens,
        "entities": entities.get("summary", {}),
    }
    return stats


def build_confidence_scores(
    entities: Dict[str, Any],
    stats: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Very simple heuristic-based confidence scoring.

    In a real deployment this would be replaced / augmented by
    ML models or more advanced scoring.
    """
    total_results = stats.get("results_total", 0) or 0
    total_sources = stats.get("scraped_sources_total", 0) or 0

    base = 0.2
    if total_sources > 10:
        base += 0.2
    if total_results > 30:
        base += 0.1

    entity_summary = entities.get("summary", {})
    signal_entities = sum(entity_summary.values())
    if signal_entities > 50:
        base += 0.2
    elif signal_entities > 10:
        base += 0.1

    base = max(0.1, min(0.95, base))

    return {
        "overall": base,
        "meta": {
            "sources": total_sources,
            "results": total_results,
            "signal_entities": signal_entities,
        },
    }


