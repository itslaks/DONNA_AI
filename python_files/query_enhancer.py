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

