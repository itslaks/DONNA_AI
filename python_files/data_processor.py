"""
data_processor.py
Data processing and intelligence extraction layer.

Responsibilities:
- Entity recognition and extraction (emails, IPs, domains, hashes, etc.)
- Pattern detection and simple heuristics
- Data validation and sanitization
- Confidence scoring helpers
"""

import re
from collections import Counter
from typing import Any, Dict, Iterable, List, Tuple


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
IPV4_RE = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"
)
DOMAIN_RE = re.compile(r"\b[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{32,64}\b")


def _iter_text(chunks: Dict[str, str]) -> Iterable[Tuple[str, str]]:
    for key, text in chunks.items():
        if not isinstance(text, str):
            continue
        yield key, text


def extract_entities(scraped_content: Dict[str, str]) -> Dict[str, Any]:
    """Extract common OSINT entities from scraped text."""
    emails: List[str] = []
    ips: List[str] = []
    domains: List[str] = []
    hashes: List[str] = []

    for _, text in _iter_text(scraped_content):
        emails.extend(EMAIL_RE.findall(text))
        ips.extend(IPV4_RE.findall(text))
        domains.extend(DOMAIN_RE.findall(text))
        hashes.extend(HASH_RE.findall(text))

    entities = {
        "emails": sorted(set(emails)),
        "ips": sorted(set(ips)),
        "domains": sorted(set(domains)),
        "hashes": sorted(set(hashes)),
    }
    entities["summary"] = {
        "emails": len(entities["emails"]),
        "ips": len(entities["ips"]),
        "domains": len(entities["domains"]),
        "hashes": len(entities["hashes"]),
    }
    return entities


def normalize_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize and deduplicate search results."""
    seen_links = set()
    normalized: List[Dict[str, Any]] = []

    for r in results:
        link = (r.get("link") or "").strip()
        if not link or link in seen_links:
            continue
        seen_links.add(link)
        normalized.append(
            {
                "title": r.get("title") or "",
                "snippet": r.get("snippet") or r.get("description") or "",
                "link": link,
                "type": r.get("type") or "unknown",
                "source": r.get("source") or "",
            }
        )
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


