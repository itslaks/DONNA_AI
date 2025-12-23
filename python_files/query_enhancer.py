"""
query_enhancer.py
Advanced query processing and expansion.
Improves search accuracy through query enhancement.
"""

import re
from typing import List, Dict, Any, Set
from urllib.parse import quote_plus

# Common query expansion patterns
QUERY_EXPANSIONS = {
    'email': ['email address', 'contact', 'mail'],
    'password': ['pass', 'pwd', 'credential', 'login'],
    'breach': ['data breach', 'leak', 'compromise', 'hack'],
    'threat': ['malware', 'virus', 'attack', 'exploit'],
    'person': ['individual', 'user', 'account', 'profile'],
    'company': ['organization', 'corporation', 'business', 'firm'],
    'domain': ['website', 'site', 'url', 'domain name'],
    'ip': ['ip address', 'internet protocol', 'network address'],
    'hash': ['checksum', 'digest', 'fingerprint', 'hash value']
}

# Stop words to remove for better matching
STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
    'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that',
    'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
}


# Lightweight patterns to understand what the user is searching for.
# This helps us route queries like emails, IPs, usernames, and company names
# to the most relevant data sources and boost matching results.
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
IPV4_RE = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
)
IPV6_RE = re.compile(
    r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b|"
    r"\b::1\b|"
    r"\b(?:[0-9a-fA-F]{1,4}:)*::(?:[0-9a-fA-F]{1,4}:)*[0-9a-fA-F]{1,4}\b"
)
DOMAIN_RE = re.compile(
    r"\b[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*"
    r"\.[a-zA-Z]{2,}\b"
)
BTC_RE = re.compile(r"\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b")
ETH_RE = re.compile(r"\b0x[a-fA-F0-9]{40}\b")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{32,64}\b")


def expand_query(query: str) -> List[str]:
    """
    Expand query with related terms for better search coverage.
    
    Returns:
        List of query variations
    """
    query_lower = query.lower().strip()
    variations = [query]  # Original query first
    
    # Check for expansion patterns
    for pattern, expansions in QUERY_EXPANSIONS.items():
        if pattern in query_lower:
            for expansion in expansions:
                expanded = query_lower.replace(pattern, expansion)
                if expanded not in variations:
                    variations.append(expanded)
    
    # Add quoted version for exact match
    if ' ' in query and not query.startswith('"'):
        variations.append(f'"{query}"')
    
    # Add wildcard variations for partial matches
    words = query.split()
    if len(words) > 1:
        # Try without last word
        variations.append(' '.join(words[:-1]))
        # Try without first word
        variations.append(' '.join(words[1:]))
    
    return variations[:5]  # Limit to 5 variations


def detect_query_intent(query: str) -> Dict[str, Any]:
    """
    Detect what kind of thing the user is searching for.

    Returns a dict like:
        {
            "type": "email" | "ip" | "domain" | "username" | "company" | "hash" | "crypto" | "generic",
            "value": original_query_string
        }

    This is intentionally lightweight (no heavy ML) so it can run on every search.
    """
    q = (query or "").strip()
    q_lower = q.lower()

    # Exact entity-style matches first
    if EMAIL_RE.fullmatch(q):
        return {"type": "email", "value": q}

    if IPV4_RE.fullmatch(q) or IPV6_RE.fullmatch(q):
        return {"type": "ip", "value": q}

    # Pure domain (no scheme/path)
    if DOMAIN_RE.fullmatch(q) and " " not in q:
        return {"type": "domain", "value": q}

    # Crypto addresses
    if BTC_RE.fullmatch(q):
        return {"type": "crypto_btc", "value": q}
    if ETH_RE.fullmatch(q):
        return {"type": "crypto_eth", "value": q}

    # Hashes (MD5/SHA-1/SHA-256 etc.)
    if HASH_RE.fullmatch(q):
        return {"type": "hash", "value": q}

    # Username heuristics: no spaces, reasonable length, mostly word chars
    if " " not in q and 3 <= len(q) <= 32 and re.fullmatch(r"[A-Za-z0-9._-]+", q):
        return {"type": "username", "value": q}

    # Company / organisation name heuristics:
    # - multiple words
    # - contains common company suffixes OR looks like a proper-noun phrase
    words = q.strip().split()
    if len(words) >= 2:
        suffixes = ("inc", "inc.", "corp", "corp.", "ltd", "ltd.", "llc", "gmbh", "plc", "sa", "ag")
        if any(w.lower().rstrip(".,") in suffixes for w in words):
            return {"type": "company", "value": q}

        # Heuristic: at least 2 words start with uppercase → likely a proper name
        proper_words = [w for w in words if w[:1].isupper()]
        if len(proper_words) >= 2:
            return {"type": "company", "value": q}

    # Fallback
    return {"type": "generic", "value": q}


def extract_keywords(query: str) -> List[str]:
    """Extract important keywords from query."""
    # Remove stop words
    words = re.findall(r'\b\w+\b', query.lower())
    keywords = [w for w in words if w not in STOP_WORDS and len(w) > 2]
    
    # Prioritize longer words
    keywords.sort(key=len, reverse=True)
    
    return keywords[:10]  # Top 10 keywords


def build_search_queries(query: str) -> List[Dict[str, Any]]:
    """
    Build multiple search query variations with metadata.
    
    Returns:
        List of query dicts with variations and weights
    """
    base_query = query.strip()
    keywords = extract_keywords(base_query)
    variations = expand_query(base_query)
    
    queries = []
    
    # Original query (highest weight)
    queries.append({
        'query': base_query,
        'weight': 1.0,
        'type': 'original',
        'keywords': keywords
    })
    
    # Variations (lower weight)
    for i, variation in enumerate(variations[1:], 1):
        queries.append({
            'query': variation,
            'weight': 0.8 - (i * 0.1),
            'type': 'variation',
            'keywords': extract_keywords(variation)
        })
    
    return queries


def calculate_query_similarity(query1: str, query2: str) -> float:
    """Calculate similarity between two queries (0.0 to 1.0)."""
    words1 = set(re.findall(r'\b\w+\b', query1.lower()))
    words2 = set(re.findall(r'\b\w+\b', query2.lower()))
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0


def enhance_search_results(query: str, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Enhance search results with query-specific scoring.
    
    Args:
        query: Original search query
        results: List of search results
        
    Returns:
        Enhanced results with improved relevance scores
    """
    keywords = extract_keywords(query)
    query_lower = query.lower()
    
    for result in results:
        title = (result.get('title') or '').lower()
        snippet = (result.get('snippet') or '').lower()
        url = (result.get('link') or result.get('url') or '').lower()
        
        # Calculate keyword density
        text = f"{title} {snippet} {url}"
        keyword_matches = sum(1 for kw in keywords if kw in text)
        keyword_density = keyword_matches / len(keywords) if keywords else 0
        
        # Boost score based on keyword density
        current_score = result.get('relevance_score', 0.5)
        boost = keyword_density * 0.2  # Up to 20% boost
        result['relevance_score'] = min(1.0, current_score + boost)
        result['keyword_matches'] = keyword_matches
        result['keyword_density'] = keyword_density
    
    return results

