"""
entity_relationships.py
Advanced entity relationship mapping and pattern analysis.
Identifies connections between extracted entities.
"""

from typing import Dict, List, Any, Set, Tuple
from collections import defaultdict
import re


def build_entity_graph(entities: Dict[str, Any], sources: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Build a graph of entity relationships.
    
    Args:
        entities: Extracted entities dict
        sources: List of source dicts with scraped content
        
    Returns:
        Graph structure with relationships
    """
    emails = entities.get("emails", [])
    domains = entities.get("domains", [])
    ips = entities.get("ips", [])
    hashes = entities.get("hashes", [])
    
    relationships = {
        "email_to_domain": [],
        "domain_to_ip": [],
        "email_to_ip": [],
        "hash_to_domain": [],
        "clusters": []
    }
    
    # Map email -> domain relationships
    email_domain_map = defaultdict(set)
    for email in emails:
        if "@" in email:
            domain = email.split("@")[1].lower()
            email_domain_map[domain].add(email)
            if domain in [d.lower() for d in domains]:
                relationships["email_to_domain"].append({
                    "email": email,
                    "domain": domain,
                    "strength": "direct"
                })
    
    # Find domain clusters (emails sharing same domain)
    for domain, email_set in email_domain_map.items():
        if len(email_set) > 1:
            relationships["clusters"].append({
                "type": "email_domain_cluster",
                "domain": domain,
                "emails": list(email_set),
                "count": len(email_set)
            })
    
    # Analyze IP to domain relationships from sources
    for source in sources:
        url = source.get("link") or source.get("url", "")
        content = source.get("content_preview", "") or source.get("snippet", "")
        
        if not url or not content:
            continue
        
        # Extract domain from URL
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            source_domain = parsed.netloc.lower()
            
            # Find IPs mentioned in same source
            ip_pattern = r'\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b'
            found_ips = re.findall(ip_pattern, content)
            
            for ip in found_ips:
                if ip in ips:
                    relationships["domain_to_ip"].append({
                        "domain": source_domain,
                        "ip": ip,
                        "source": url,
                        "strength": "co-occurrence"
                    })
        except Exception as rel_error:
            logger.debug(f"Relationship extraction failed (non-critical): {rel_error}")
    
    return relationships


def analyze_entity_patterns(entities: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze patterns in extracted entities.
    
    Returns:
        Pattern analysis dict
    """
    emails = entities.get("emails", [])
    domains = entities.get("domains", [])
    ips = entities.get("ips", [])
    
    patterns = {
        "email_patterns": {},
        "domain_patterns": {},
        "temporal_patterns": {},
        "geographic_patterns": {}
    }
    
    # Analyze email patterns
    email_domains = defaultdict(int)
    for email in emails:
        if "@" in email:
            domain = email.split("@")[1].lower()
            email_domains[domain] += 1
    
    patterns["email_patterns"] = {
        "top_domains": sorted(email_domains.items(), key=lambda x: x[1], reverse=True)[:10],
        "unique_domains": len(email_domains),
        "total_emails": len(emails)
    }
    
    # Analyze domain patterns
    tlds = defaultdict(int)
    for domain in domains:
        parts = domain.split(".")
        if len(parts) > 1:
            tld = parts[-1].lower()
            tlds[tld] += 1
    
    patterns["domain_patterns"] = {
        "top_tlds": sorted(tlds.items(), key=lambda x: x[1], reverse=True)[:10],
        "unique_tlds": len(tlds),
        "total_domains": len(domains)
    }
    
    return patterns


def find_entity_clusters(entities: Dict[str, Any], sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Find clusters of related entities.
    
    Returns:
        List of entity clusters
    """
    clusters = []
    
    # Email domain clusters
    email_domains = defaultdict(list)
    for email in entities.get("emails", []):
        if "@" in email:
            domain = email.split("@")[1].lower()
            email_domains[domain].append(email)
    
    for domain, email_list in email_domains.items():
        if len(email_list) > 1:
            clusters.append({
                "type": "email_domain",
                "domain": domain,
                "entities": email_list,
                "count": len(email_list),
                "confidence": "high" if len(email_list) > 3 else "medium"
            })
    
    # Source-based clusters (entities found together)
    entity_cooccurrence = defaultdict(set)
    for source in sources:
        url = source.get("link") or source.get("url", "")
        content = source.get("content_preview", "") or source.get("snippet", "")
        
        if not content:
            continue
        
        source_entities = {
            "emails": [e for e in entities.get("emails", []) if e.lower() in content.lower()],
            "domains": [d for d in entities.get("domains", []) if d.lower() in content.lower()],
            "ips": [ip for ip in entities.get("ips", []) if ip in content]
        }
        
        # Create co-occurrence sets
        all_found = []
        all_found.extend(source_entities["emails"])
        all_found.extend(source_entities["domains"])
        all_found.extend(source_entities["ips"])
        
        if len(all_found) > 1:
            entity_cooccurrence[url] = set(all_found)
    
    # Find overlapping clusters
    for url1, entities1 in entity_cooccurrence.items():
        for url2, entities2 in entity_cooccurrence.items():
            if url1 != url2:
                overlap = entities1.intersection(entities2)
                if len(overlap) > 0:
                    clusters.append({
                        "type": "co_occurrence",
                        "entities": list(overlap),
                        "sources": [url1, url2],
                        "count": len(overlap),
                        "confidence": "medium"
                    })
    
    return clusters

