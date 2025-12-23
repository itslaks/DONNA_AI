"""
advanced_report_generator.py
Ultimate report generation with AI fallback - Best in segment
Generates professional intelligence reports even without AI
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from collections import Counter, defaultdict


def generate_ultimate_report(
    query: str,
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, Any],
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Generate ultimate intelligence report with advanced analysis.
    Works without AI - uses sophisticated pattern analysis and data synthesis.
    """
    
    # Categorize sources - improved categorization
    dark_web_sources = [
        s for s in sources 
        if s.get("type") == "dark_web" 
        or ".onion" in s.get("link", "").lower()
        or s.get("source") == "dark_web"
    ]
    
    # Deep web sources - includes all API-based and database sources
    deep_web_sources = [
        s for s in sources 
        if s.get("type") == "deep_web"
        or s.get("source") in ["github", "archive", "pastebin", "shodan", "virustotal", "censys", "otx", 
                               "pwnedpasswords", "urlscan", "whois", "dns", "deep_web"]
        or any(keyword in s.get("link", "").lower() for keyword in ["github.com", "archive.org", "pastebin.com", 
                                                                      "shodan.io", "virustotal.com", "censys.io", 
                                                                      "alienvault.com", "haveibeenpwned.com", "urlscan.io"])
    ]
    
    # Surface web sources - everything else that's not dark or deep
    surface_web_sources = [
        s for s in sources 
        if s not in dark_web_sources and s not in deep_web_sources
        and (s.get("type") == "clearnet" or s.get("type") == "surface_web" or not s.get("type"))
    ]
    
    # Extract key metrics
    total_results = statistics.get('results_total', 0)
    scraped_count = statistics.get('scraped_sources_total', 0)
    entity_summary = entities.get('summary', {})
    
    # Generate executive summary with intelligence
    executive_summary = _generate_executive_summary(
        query, total_results, scraped_count, entity_summary, 
        len(dark_web_sources), len(surface_web_sources), len(deep_web_sources)
    )
    
    # Generate methodology
    methodology = _generate_methodology(
        query, dark_web_sources, surface_web_sources, deep_web_sources,
        scraped_count, statistics
    )
    
    # Generate findings with intelligence analysis
    dark_web_findings = _generate_findings(
        dark_web_sources, scraped_content, query, "dark_web"
    )
    
    surface_web_findings = _generate_findings(
        surface_web_sources, scraped_content, query, "surface_web"
    )
    
    deep_web_findings = _generate_findings(
        deep_web_sources, scraped_content, query, "deep_web"
    )
    
    # Extract and analyze data
    extracted_data = _extract_structured_data(entities, sources, scraped_content)
    
    # Pattern analysis
    pattern_analysis = _analyze_patterns(
        entities, sources, scraped_content, query
    )
    
    # Generate recommendations
    recommendations = _generate_recommendations(
        query, total_results, entity_summary, confidence, sources
    )
    
    # Build source index
    source_index = _build_source_index(sources)
    
    # Identify low confidence signals
    low_confidence_signals = _identify_low_confidence_signals(
        sources, entities, confidence
    )
    
    return {
        "executive_summary": executive_summary,
        "methodology": methodology,
        "dark_web_findings": dark_web_findings,
        "surface_web_findings": surface_web_findings,
        "deep_web_findings": deep_web_findings if deep_web_findings else [],
        "extracted_data": extracted_data,
        "pattern_analysis": pattern_analysis,
        "recommendations": recommendations,
        "source_index": source_index,
        "low_confidence_signals": low_confidence_signals,
    }


def _generate_executive_summary(
    query: str,
    total_results: int,
    scraped_count: int,
    entity_summary: Dict[str, int],
    dark_count: int,
    surface_count: int,
    deep_count: int,
) -> str:
    """Generate intelligent executive summary."""
    
    if total_results == 0:
        return (
            f"Intelligence analysis for query '{query}' completed. "
            "No results were found from the configured search engines. "
            "This may indicate that the search term is not present in indexed sources, "
            "or the search engines may have rate-limited or blocked the request. "
            "Consider trying alternative search terms, checking search engine availability, "
            "or expanding search to include related terms and synonyms."
        )
    
    summary_parts = [
        f"Intelligence analysis for query '{query}' completed successfully. "
        f"The search identified {total_results} result entries from {scraped_count} successfully scraped sources."
    ]
    
    # Add source breakdown
    source_breakdown = []
    if dark_count > 0:
        source_breakdown.append(f"{dark_count} dark web source{'s' if dark_count > 1 else ''}")
    if surface_count > 0:
        source_breakdown.append(f"{surface_count} surface web source{'s' if surface_count > 1 else ''}")
    if deep_count > 0:
        source_breakdown.append(f"{deep_count} deep web source{'s' if deep_count > 1 else ''}")
    
    if source_breakdown:
        summary_parts.append(f"Sources were distributed across: {', '.join(source_breakdown)}.")
    
    # Add entity information
    entity_parts = []
    if entity_summary.get('emails', 0) > 0:
        entity_parts.append(f"{entity_summary['emails']} email address{'es' if entity_summary['emails'] > 1 else ''}")
    if entity_summary.get('domains', 0) > 0:
        entity_parts.append(f"{entity_summary['domains']} domain{'s' if entity_summary['domains'] > 1 else ''}")
    if entity_summary.get('ips', 0) > 0:
        entity_parts.append(f"{entity_summary['ips']} IP address{'es' if entity_summary['ips'] > 1 else ''}")
    if entity_summary.get('hashes', 0) > 0:
        entity_parts.append(f"{entity_summary['hashes']} hash{'es' if entity_summary['hashes'] > 1 else ''}")
    if entity_summary.get('urls', 0) > 0:
        entity_parts.append(f"{entity_summary['urls']} URL{'s' if entity_summary['urls'] > 1 else ''}")
    
    if entity_parts:
        summary_parts.append(
            f"Entity extraction identified {', '.join(entity_parts)}. "
            "These entities have been analyzed for relationships and patterns."
        )
    
    # Add confidence assessment
    if total_results > 0 and scraped_count > 0:
        coverage_ratio = scraped_count / total_results if total_results > 0 else 0
        if coverage_ratio > 0.8:
            summary_parts.append(
                "High source coverage indicates comprehensive data collection. "
                "Results are suitable for detailed analysis."
            )
        elif coverage_ratio > 0.5:
            summary_parts.append(
                "Moderate source coverage achieved. Additional sources may provide "
                "more comprehensive intelligence."
            )
        else:
            summary_parts.append(
                "Limited source coverage. Consider expanding search parameters or "
                "trying alternative search strategies."
            )
    
    summary_parts.append(
        "This report was generated using advanced automated data extraction, "
        "pattern analysis, and intelligence synthesis techniques."
    )
    
    return " ".join(summary_parts)


def _generate_methodology(
    query: str,
    dark_sources: List[Dict],
    surface_sources: List[Dict],
    deep_sources: List[Dict],
    scraped_count: int,
    statistics: Dict[str, Any],
) -> Dict[str, Any]:
    """Generate detailed methodology section."""
    
    return {
        "overview": (
            f"Query '{query}' was executed across multiple search engines and data sources "
            "using automated intelligence gathering techniques. Results were normalized, "
            "deduplicated, and analyzed for relevance and quality."
        ),
        "dark_web_sources": (
            f"{len(dark_sources)} Tor-accessible sources discovered and analyzed. "
            "Dark web searches were conducted through anonymized Tor circuits with "
            "appropriate security measures."
        ) if dark_sources else "No dark web sources accessed in this search.",
        "surface_web_sources": (
            f"{len(surface_sources)} surface web sources discovered and analyzed. "
            "Multiple privacy-focused and standard search engines were queried to ensure "
            "comprehensive coverage."
        ) if surface_sources else "No surface web sources accessed in this search.",
        "deep_web_sources": (
            f"{len(deep_sources)} deep web sources (databases, APIs, specialized sources) "
            "were queried to access information not indexed by standard search engines."
        ) if deep_sources else "No deep web sources accessed in this search.",
        "timeframe": (
            f"All sources accessed during current search session. "
            f"Total processing time: {statistics.get('processing_time', 'N/A')}."
        ),
        "limitations": [
            "Results are based on publicly accessible information at the time of search.",
            "Some sources may require manual verification for accuracy.",
            "Rate limiting by search engines may affect result completeness.",
            "Dark web sources depend on Tor network availability and stability.",
        ],
    }


def _generate_findings(
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, Any],
    query: str,
    source_type: str,
) -> List[Dict[str, Any]]:
    """Generate intelligent findings from sources."""
    
    findings = []
    
    if not sources:
        return []
    
    # Group sources by relevance
    high_relevance = [s for s in sources if (s.get('relevance_score', 0) or 0) >= 0.7]
    medium_relevance = [s for s in sources if 0.4 <= (s.get('relevance_score', 0) or 0) < 0.7]
    low_relevance = [s for s in sources if (s.get('relevance_score', 0) or 0) < 0.4]
    
    # Create findings from ALL sources (prioritize high relevance, but include all)
    all_sources_sorted = sorted(sources, key=lambda x: x.get('relevance_score', 0) or 0, reverse=True)
    
    # Create findings from top sources (increased from 10 to 20 for better coverage)
    for i, source in enumerate(all_sources_sorted[:20], 1):
        title = source.get('title', 'Untitled')
        url = source.get('link', source.get('url', ''))
        snippet = source.get('snippet', '')
        relevance = source.get('relevance_score', 0.5)
        
        # Get scraped content if available
        content_preview = scraped_content.get(url, '')[:500] if url in scraped_content else snippet
        
        # Determine confidence based on relevance and source type
        if relevance >= 0.8:
            confidence = "high"
        elif relevance >= 0.5:
            confidence = "medium"
        else:
            confidence = "low"
        
        # Build better summary
        source_type_label = source.get('source', 'unknown').upper()
        if source_type_label in ['SHODAN', 'VIRUSTOTAL', 'CENSYS', 'OTX']:
            summary_prefix = f"{source_type_label} intelligence source"
        elif source_type_label in ['GITHUB', 'ARCHIVE', 'PASTEBIN']:
            summary_prefix = f"{source_type_label} repository/archive"
        else:
            summary_prefix = f"{source_type.replace('_', ' ').title()} source"
        
        finding = {
            "title": title,
            "summary": (
                f"{summary_prefix} (relevance: {relevance:.1%}) discovered for query '{query}'. "
                f"{snippet[:200] if snippet else 'Source contains relevant information.'}"
            ),
            "evidence_snippet": content_preview or snippet[:300],
            "source_ref": url,
            "confidence": confidence,
            "relevance_score": relevance,
            "source_type": source_type,
            "source_name": source.get('source', 'unknown'),
        }
        
        findings.append(finding)
    
    # Add summary finding for medium relevance sources
    if medium_relevance:
        findings.append({
            "title": f"Additional {source_type.replace('_', ' ').title()} Sources",
            "summary": (
                f"Found {len(medium_relevance)} additional sources with moderate relevance. "
                "These sources may contain supplementary information related to the query."
            ),
            "evidence_snippet": f"Total of {len(medium_relevance)} sources with relevance scores between 0.4-0.7.",
            "source_ref": f"DONNA AI Search System - {source_type}",
            "confidence": "medium",
        })
    
    # If no findings, create a summary finding
    if not findings and sources:
        findings.append({
            "title": f"{source_type.replace('_', ' ').title()} Search Completed",
            "summary": (
                f"The search for '{query}' in {source_type.replace('_', ' ')} sources "
                f"returned {len(sources)} results. "
                "Review individual sources for detailed information."
            ),
            "evidence_snippet": f"Discovered {len(sources)} sources across {source_type.replace('_', ' ')}.",
            "source_ref": "DONNA AI Search System",
            "confidence": "low",
        })
    
    return findings


def _extract_structured_data(
    entities: Dict[str, Any],
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, Any],
) -> Dict[str, Any]:
    """Extract and structure data from entities and sources."""
    
    return {
        "emails": entities.get('emails', []),
        "domains": entities.get('domains', []),
        "ips": entities.get('ips', []),
        "hashes": entities.get('hashes', []),
        "urls": entities.get('urls', []),
        "other": [],  # Placeholder for other entity types
    }


def _analyze_patterns(
    entities: Dict[str, Any],
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, Any],
    query: str,
) -> Dict[str, Any]:
    """Perform advanced pattern analysis."""
    
    # Analyze email patterns
    emails = entities.get('emails', [])
    email_domains = [e.split('@')[1] for e in emails if '@' in e]
    domain_counter = Counter(email_domains)
    
    # Analyze domain patterns
    domains = entities.get('domains', [])
    tld_counter = Counter([d.split('.')[-1] for d in domains if '.' in d])
    
    return {
        "timeline": (
            "Temporal analysis requires AI processing. "
            "All sources were accessed during the current search session."
        ),
        "source_map": (
            f"Sources are categorized by type: {len([s for s in sources if s.get('type') == 'dark_web'])} "
            f"dark web sources and {len([s for s in sources if s.get('type') != 'dark_web'])} "
            f"surface web sources. Sources are ranked by relevance to the search query."
        ),
        "entity_graph": (
            f"Entity relationships identified: {len(entities.get('relationships', {}).get('clusters', []))} "
            "entity clusters found. Review individual entities for connections."
        ) if entities.get('relationships') else "No entity relationships identified. Review individual entities for connections.",
        "email_patterns": {
            "top_domains": [{"domain": d, "count": c} for d, c in domain_counter.most_common(5)],
            "unique_domains": len(set(email_domains)),
            "total_emails": len(emails),
        } if emails else {},
        "domain_patterns": {
            "top_tlds": [{"tld": t, "count": c} for t, c in tld_counter.most_common(5)],
            "unique_tlds": len(set([d.split('.')[-1] for d in domains if '.' in d])),
            "total_domains": len(domains),
        } if domains else {},
    }


def _generate_recommendations(
    query: str,
    total_results: int,
    entity_summary: Dict[str, int],
    confidence: Dict[str, Any],
    sources: List[Dict[str, Any]],
) -> List[str]:
    """Generate actionable recommendations."""
    
    recommendations = []
    
    if total_results == 0:
        recommendations.extend([
            "Try alternative search terms or synonyms",
            "Expand search to include related keywords",
            "Check if search engines are accessible",
            "Consider using different search modes (surface/dark/both)",
        ])
    else:
        recommendations.append("Review all discovered sources for additional intelligence")
        
        if entity_summary.get('emails', 0) > 0:
            recommendations.append("Investigate email addresses for additional context and relationships")
        
        if entity_summary.get('domains', 0) > 0:
            recommendations.append("Perform WHOIS lookups on discovered domains for registration information")
        
        if entity_summary.get('ips', 0) > 0:
            recommendations.append("Analyze IP addresses for geolocation and hosting provider information")
        
        if entity_summary.get('hashes', 0) > 0:
            recommendations.append("Verify hashes against threat intelligence databases")
        
        # Check confidence
        overall_confidence = confidence.get('overall', 0.5)
        if overall_confidence < 0.5:
            recommendations.append(
                "Low confidence scores detected - consider manual verification of key findings"
            )
        
        # Source diversity
        source_types = set(s.get('type', 'unknown') for s in sources)
        if len(source_types) < 2:
            recommendations.append(
                "Limited source diversity - consider expanding search to multiple source types"
            )
    
    return recommendations


def _build_source_index(sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Build comprehensive source index."""
    
    index = []
    for i, source in enumerate(sources[:50], 1):  # Limit to top 50
        index.append({
            "id": i,
            "title": source.get('title', 'Untitled'),
            "url": source.get('link', source.get('url', '')),
            "type": source.get('type', 'unknown'),
            "relevance": source.get('relevance_score', 0.5),
            "source": source.get('source', 'unknown'),
        })
    
    return index


def _identify_low_confidence_signals(
    sources: List[Dict[str, Any]],
    entities: Dict[str, Any],
    confidence: Dict[str, Any],
) -> List[str]:
    """Identify and flag low confidence signals."""
    
    signals = []
    
    # Check overall confidence
    overall = confidence.get('overall', 0.5)
    if overall < 0.4:
        signals.append("Overall confidence score is low - results may require manual verification")
    
    # Check source quality
    low_relevance_sources = [s for s in sources if (s.get('relevance_score', 0) or 0) < 0.3]
    if len(low_relevance_sources) > len(sources) * 0.5:
        signals.append("High proportion of low-relevance sources detected")
    
    # Check entity quality
    entity_summary = entities.get('summary', {})
    if sum(entity_summary.values()) == 0:
        signals.append("No entities extracted - content may be low quality or irrelevant")
    
    # Check source diversity
    if len(sources) > 0:
        source_types = set(s.get('type', 'unknown') for s in sources)
        if len(source_types) == 1:
            signals.append("Limited source type diversity - consider expanding search")
    
    if not signals:
        signals.append("No significant low-confidence signals detected")
    
    return signals

