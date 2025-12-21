"""
threat_intelligence.py
Threat intelligence integration for DONNA AI.

Integrates with various threat intelligence APIs to enrich search results
with threat scores and indicators.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional
import requests
from datetime import datetime

from python_files.config import Config


class ThreatIntelligence:
    """
    Threat intelligence aggregator.
    Queries multiple TI sources and aggregates results.
    """
    
    def __init__(self):
        self.virustotal_key = Config.VIRUSTOTAL_API_KEY
        self.abuseipdb_key = Config.ABUSEIPDB_API_KEY
        self.greynoise_key = Config.GREYNOISE_API_KEY
    
    def analyze_entity(self, entity: str, entity_type: str) -> Dict[str, Any]:
        """
        Analyze an entity (IP, domain, hash, etc.) for threat indicators.
        
        Args:
            entity: The entity to analyze
            entity_type: Type of entity (ip, domain, email, hash, url)
            
        Returns:
            Dictionary with threat intelligence data
        """
        if not Config.ENABLE_THREAT_INTEL:
            return {}
        
        threat_data = {
            "entity": entity,
            "type": entity_type,
            "threat_score": 0.0,
            "indicators": [],
            "sources": {},
            "timestamp": datetime.now().isoformat()
        }
        
        # Analyze based on entity type
        if entity_type == "ip":
            threat_data.update(self._analyze_ip(entity))
        elif entity_type == "domain":
            threat_data.update(self._analyze_domain(entity))
        elif entity_type == "hash":
            threat_data.update(self._analyze_hash(entity))
        elif entity_type == "url":
            threat_data.update(self._analyze_url(entity))
        elif entity_type == "email":
            threat_data.update(self._analyze_email(entity))
        
        # Calculate overall threat score
        threat_data["threat_score"] = self._calculate_threat_score(threat_data)
        
        return threat_data
    
    def _analyze_ip(self, ip: str) -> Dict[str, Any]:
        """Analyze IP address for threats."""
        indicators = []
        sources = {}
        
        # VirusTotal IP analysis
        if self.virustotal_key:
            vt_data = self._query_virustotal_ip(ip)
            if vt_data:
                sources["virustotal"] = vt_data
                if vt_data.get("detected_urls", 0) > 0:
                    indicators.append({
                        "type": "malicious_urls",
                        "severity": "high",
                        "description": f"IP associated with {vt_data['detected_urls']} malicious URLs",
                        "source": "virustotal"
                    })
        
        # AbuseIPDB analysis
        if self.abuseipdb_key:
            abuse_data = self._query_abuseipdb(ip)
            if abuse_data:
                sources["abuseipdb"] = abuse_data
                abuse_count = abuse_data.get("abuse_confidence", 0)
                if abuse_count > 50:
                    indicators.append({
                        "type": "abuse_reports",
                        "severity": "high" if abuse_count > 75 else "medium",
                        "description": f"Abuse confidence: {abuse_count}%",
                        "source": "abuseipdb"
                    })
        
        # GreyNoise analysis
        if self.greynoise_key:
            gn_data = self._query_greynoise(ip)
            if gn_data:
                sources["greynoise"] = gn_data
                if gn_data.get("noise", False):
                    indicators.append({
                        "type": "internet_scanner",
                        "severity": "medium",
                        "description": "IP identified as internet scanner",
                        "source": "greynoise"
                    })
                if gn_data.get("classification") == "malicious":
                    indicators.append({
                        "type": "malicious",
                        "severity": "high",
                        "description": "IP classified as malicious",
                        "source": "greynoise"
                    })
        
        return {
            "indicators": indicators,
            "sources": sources
        }
    
    def _analyze_domain(self, domain: str) -> Dict[str, Any]:
        """Analyze domain for threats."""
        indicators = []
        sources = {}
        
        # VirusTotal domain analysis
        if self.virustotal_key:
            vt_data = self._query_virustotal_domain(domain)
            if vt_data:
                sources["virustotal"] = vt_data
                if vt_data.get("detected_urls", 0) > 0:
                    indicators.append({
                        "type": "malicious_urls",
                        "severity": "high",
                        "description": f"Domain associated with {vt_data['detected_urls']} malicious URLs",
                        "source": "virustotal"
                    })
        
        return {
            "indicators": indicators,
            "sources": sources
        }
    
    def _analyze_hash(self, hash_value: str) -> Dict[str, Any]:
        """Analyze file hash for threats."""
        indicators = []
        sources = {}
        
        # VirusTotal hash analysis
        if self.virustotal_key:
            vt_data = self._query_virustotal_hash(hash_value)
            if vt_data:
                sources["virustotal"] = vt_data
                positives = vt_data.get("positives", 0)
                total = vt_data.get("total", 0)
                if positives > 0:
                    severity = "high" if positives > total * 0.5 else "medium"
                    indicators.append({
                        "type": "malware_detection",
                        "severity": severity,
                        "description": f"Detected by {positives}/{total} antivirus engines",
                        "source": "virustotal"
                    })
        
        return {
            "indicators": indicators,
            "sources": sources
        }
    
    def _analyze_url(self, url: str) -> Dict[str, Any]:
        """Analyze URL for threats."""
        indicators = []
        sources = {}
        
        # Extract domain from URL
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc
        
        # Analyze domain
        domain_data = self._analyze_domain(domain)
        indicators.extend(domain_data.get("indicators", []))
        sources.update(domain_data.get("sources", {}))
        
        # VirusTotal URL analysis
        if self.virustotal_key:
            vt_data = self._query_virustotal_url(url)
            if vt_data:
                sources["virustotal_url"] = vt_data
                if vt_data.get("positives", 0) > 0:
                    indicators.append({
                        "type": "malicious_url",
                        "severity": "high",
                        "description": "URL flagged as malicious",
                        "source": "virustotal"
                    })
        
        return {
            "indicators": indicators,
            "sources": sources
        }
    
    def _analyze_email(self, email: str) -> Dict[str, Any]:
        """Analyze email for threats (breaches, etc.)."""
        indicators = []
        sources = {}
        
        # HaveIBeenPwned check
        hibp_data = self._query_hibp_email(email)
        if hibp_data:
            sources["haveibeenpwned"] = hibp_data
            breach_count = hibp_data.get("breach_count", 0)
            if breach_count > 0:
                indicators.append({
                    "type": "data_breach",
                    "severity": "medium",
                    "description": f"Email found in {breach_count} data breaches",
                    "source": "haveibeenpwned"
                })
        
        return {
            "indicators": indicators,
            "sources": sources
        }
    
    def _query_virustotal_ip(self, ip: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for IP information."""
        try:
            url = f"https://www.virustotal.com/vtapi/v2/ip-address/report"
            params = {"apikey": self.virustotal_key, "ip": ip}
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("response_code") == 1:
                    return {
                        "detected_urls": len(data.get("detected_urls", [])),
                        "undetected_urls": len(data.get("undetected_urls", [])),
                        "detected_samples": len(data.get("detected_samples", [])),
                    }
        except Exception as e:
            print(f"[THREAT_INTEL] VirusTotal IP query error: {e}")
        return None
    
    def _query_virustotal_domain(self, domain: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for domain information."""
        try:
            url = f"https://www.virustotal.com/vtapi/v2/domain/report"
            params = {"apikey": self.virustotal_key, "domain": domain}
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("response_code") == 1:
                    return {
                        "detected_urls": len(data.get("detected_urls", [])),
                        "undetected_urls": len(data.get("undetected_urls", [])),
                    }
        except Exception as e:
            print(f"[THREAT_INTEL] VirusTotal domain query error: {e}")
        return None
    
    def _query_virustotal_hash(self, hash_value: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for hash information."""
        try:
            url = f"https://www.virustotal.com/vtapi/v2/file/report"
            params = {"apikey": self.virustotal_key, "resource": hash_value}
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("response_code") == 1:
                    return {
                        "positives": data.get("positives", 0),
                        "total": data.get("total", 0),
                        "scan_date": data.get("scan_date", ""),
                    }
        except Exception as e:
            print(f"[THREAT_INTEL] VirusTotal hash query error: {e}")
        return None
    
    def _query_virustotal_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for URL information."""
        try:
            url_api = f"https://www.virustotal.com/vtapi/v2/url/report"
            params = {"apikey": self.virustotal_key, "resource": url}
            response = requests.get(url_api, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("response_code") == 1:
                    return {
                        "positives": data.get("positives", 0),
                        "total": data.get("total", 0),
                    }
        except Exception as e:
            print(f"[THREAT_INTEL] VirusTotal URL query error: {e}")
        return None
    
    def _query_abuseipdb(self, ip: str) -> Optional[Dict[str, Any]]:
        """Query AbuseIPDB for IP reputation."""
        try:
            url = "https://api.abuseipdb.com/api/v2/check"
            headers = {"Key": self.abuseipdb_key, "Accept": "application/json"}
            params = {"ipAddress": ip, "maxAgeInDays": 90, "verbose": ""}
            response = requests.get(url, headers=headers, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                result = data.get("data", {})
                return {
                    "abuse_confidence": result.get("abuseConfidencePercentage", 0),
                    "is_public": result.get("isPublic", False),
                    "usage_type": result.get("usageType", ""),
                    "country": result.get("countryCode", ""),
                }
        except Exception as e:
            print(f"[THREAT_INTEL] AbuseIPDB query error: {e}")
        return None
    
    def _query_greynoise(self, ip: str) -> Optional[Dict[str, Any]]:
        """Query GreyNoise for IP information."""
        try:
            url = f"https://api.greynoise.io/v3/community/{ip}"
            headers = {"key": self.greynoise_key, "Accept": "application/json"}
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "noise": data.get("noise", False),
                    "riot": data.get("riot", False),
                    "classification": data.get("classification", "unknown"),
                    "name": data.get("name", ""),
                }
        except Exception as e:
            print(f"[THREAT_INTEL] GreyNoise query error: {e}")
        return None
    
    def _query_hibp_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Query HaveIBeenPwned for email breaches."""
        try:
            import hashlib
            email_hash = hashlib.sha1(email.lower().encode()).hexdigest().upper()
            prefix = email_hash[:5]
            suffix = email_hash[5:]
            
            url = f"https://api.pwnedpasswords.com/range/{prefix}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                for line in response.text.splitlines():
                    if line.startswith(suffix):
                        count = int(line.split(':')[1])
                        return {"breach_count": count}
        except Exception as e:
            print(f"[THREAT_INTEL] HIBP query error: {e}")
        return None
    
    def _calculate_threat_score(self, threat_data: Dict[str, Any]) -> float:
        """Calculate overall threat score from indicators."""
        indicators = threat_data.get("indicators", [])
        if not indicators:
            return 0.0
        
        score = 0.0
        for indicator in indicators:
            severity = indicator.get("severity", "low")
            if severity == "high":
                score += 0.4
            elif severity == "medium":
                score += 0.2
            else:
                score += 0.1
        
        # Cap at 1.0
        return min(1.0, score)
    
    def enrich_results(self, results: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """
        Enrich search results with threat intelligence.
        
        Args:
            results: List of search results
            query: Search query
            
        Returns:
            Enriched results with threat intelligence data
        """
        if not Config.ENABLE_THREAT_INTEL:
            return results
        
        # Extract entities from results
        from python_files.data_processor import extract_entities
        
        for result in results[:20]:  # Limit to first 20 for performance
            # Extract entities from result
            scraped = {result.get("link", ""): result.get("snippet", "")}
            entities = extract_entities(scraped)
            
            # Analyze IPs
            for ip in entities.get("ips", [])[:3]:  # Limit to 3 IPs per result
                threat_data = self.analyze_entity(ip, "ip")
                if threat_data.get("threat_score", 0) > 0:
                    if "threat_intel" not in result:
                        result["threat_intel"] = {}
                    result["threat_intel"][ip] = threat_data
            
            # Analyze domains
            for domain in entities.get("domains", [])[:3]:  # Limit to 3 domains per result
                threat_data = self.analyze_entity(domain, "domain")
                if threat_data.get("threat_score", 0) > 0:
                    if "threat_intel" not in result:
                        result["threat_intel"] = {}
                    result["threat_intel"][domain] = threat_data
        
        return results


# Global instance
_threat_intel = None

def get_threat_intel() -> ThreatIntelligence:
    """Get or create global threat intelligence instance."""
    global _threat_intel
    if _threat_intel is None:
        _threat_intel = ThreatIntelligence()
    return _threat_intel

