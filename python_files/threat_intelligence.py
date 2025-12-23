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
        self.otx_key = Config.OTX_API_key  # Note: lowercase 'key' to match .env
    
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
        
        # OTX (AlienVault) analysis
        if self.otx_key:
            otx_data = self._query_otx_ip(ip)
            if otx_data:
                sources["otx"] = otx_data
                pulse_count = otx_data.get("pulse_count", 0)
                if pulse_count > 0:
                    severity = "high" if pulse_count > 5 else "medium"
                    indicators.append({
                        "type": "threat_pulses",
                        "severity": severity,
                        "description": f"Found in {pulse_count} threat intelligence pulses",
                        "source": "otx"
                    })
                if otx_data.get("malicious", False):
                    indicators.append({
                        "type": "malicious_ip",
                        "severity": "high",
                        "description": "IP flagged as malicious in OTX",
                        "source": "otx"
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
        
        # OTX (AlienVault) domain analysis
        if self.otx_key:
            otx_data = self._query_otx_domain(domain)
            if otx_data:
                sources["otx"] = otx_data
                pulse_count = otx_data.get("pulse_count", 0)
                if pulse_count > 0:
                    severity = "high" if pulse_count > 5 else "medium"
                    indicators.append({
                        "type": "threat_pulses",
                        "severity": severity,
                        "description": f"Found in {pulse_count} threat intelligence pulses",
                        "source": "otx"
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
        
        # OTX (AlienVault) hash analysis
        if self.otx_key:
            otx_data = self._query_otx_hash(hash_value)
            if otx_data:
                sources["otx"] = otx_data
                pulse_count = otx_data.get("pulse_count", 0)
                if pulse_count > 0:
                    indicators.append({
                        "type": "threat_pulses",
                        "severity": "high" if pulse_count > 3 else "medium",
                        "description": f"Hash found in {pulse_count} threat intelligence pulses",
                        "source": "otx"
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
        
        # Note: Pwned Passwords API is for passwords, not emails
        # Email breach checking would require HIBP API (paid)
        # Keeping this method for future integration if needed
        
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
    
    def _query_pwned_password(self, password: str) -> Optional[Dict[str, Any]]:
        """Query Pwned Passwords API for password breaches."""
        try:
            import hashlib
            sha1 = hashlib.sha1(password.encode()).hexdigest().upper()
            prefix = sha1[:5]
            suffix = sha1[5:]
            
            url = f"https://api.pwnedpasswords.com/range/{prefix}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                for line in response.text.splitlines():
                    if line.startswith(suffix):
                        count = int(line.split(':')[1])
                        return {"breach_count": count}
        except Exception as e:
            print(f"[THREAT_INTEL] Pwned Passwords query error: {e}")
        return None
    
    def _query_otx_ip(self, ip: str) -> Optional[Dict[str, Any]]:
        """Query OTX (AlienVault) for IP threat intelligence."""
        if not self.otx_key:
            return None
        try:
            url = f"https://otx.alienvault.com/api/v1/indicators/IPv4/{ip}/general"
            headers = {"X-OTX-API-KEY": self.otx_key, "Accept": "application/json"}
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                pulse_info = data.get("pulse_info", {})
                pulses = pulse_info.get("pulses", [])
                pulse_count = len(pulses)
                reputation = data.get("reputation", 0)
                
                # Limit pulse data to prevent large responses
                pulse_data = []
                for pulse in pulses[:5]:
                    pulse_data.append({
                        "id": pulse.get("id"),
                        "name": pulse.get("name", "")[:100],  # Limit name length
                        "description": pulse.get("description", "")[:200] if pulse.get("description") else ""
                    })
                
                return {
                    "pulse_count": pulse_count,
                    "reputation": reputation,
                    "malicious": reputation < 0,
                    "pulses": pulse_data,
                    "validation": data.get("validation", [])[:10]  # Limit validation data
                }
            elif response.status_code == 404:
                # IP not found in OTX is not an error
                return None
            elif response.status_code == 403:
                print(f"[THREAT_INTEL] OTX API key invalid or rate limited")
                return None
        except requests.exceptions.Timeout:
            print(f"[THREAT_INTEL] OTX IP query timeout for {ip}")
        except requests.exceptions.RequestException as e:
            print(f"[THREAT_INTEL] OTX IP query error: {str(e)[:100]}")
        except (KeyError, ValueError, TypeError) as e:
            print(f"[THREAT_INTEL] OTX IP response parsing error: {str(e)[:100]}")
        except Exception as e:
            print(f"[THREAT_INTEL] OTX IP query unexpected error: {str(e)[:100]}")
        return None
    
    def _query_otx_domain(self, domain: str) -> Optional[Dict[str, Any]]:
        """Query OTX (AlienVault) for domain threat intelligence."""
        if not self.otx_key:
            return None
        try:
            url = f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/general"
            headers = {"X-OTX-API-KEY": self.otx_key, "Accept": "application/json"}
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                pulse_info = data.get("pulse_info", {})
                pulses = pulse_info.get("pulses", [])
                pulse_count = len(pulses)
                
                # Limit pulse data
                pulse_data = []
                for pulse in pulses[:5]:
                    pulse_data.append({
                        "id": pulse.get("id"),
                        "name": pulse.get("name", "")[:100],
                        "description": pulse.get("description", "")[:200] if pulse.get("description") else ""
                    })
                
                return {
                    "pulse_count": pulse_count,
                    "pulses": pulse_data,
                    "whois": data.get("whois", "")[:500] if data.get("whois") else ""  # Limit whois data
                }
            elif response.status_code == 404:
                return None
            elif response.status_code == 403:
                print(f"[THREAT_INTEL] OTX API key invalid or rate limited")
                return None
        except requests.exceptions.Timeout:
            print(f"[THREAT_INTEL] OTX domain query timeout for {domain}")
        except requests.exceptions.RequestException as e:
            print(f"[THREAT_INTEL] OTX domain query error: {str(e)[:100]}")
        except (KeyError, ValueError, TypeError) as e:
            print(f"[THREAT_INTEL] OTX domain response parsing error: {str(e)[:100]}")
        except Exception as e:
            print(f"[THREAT_INTEL] OTX domain query unexpected error: {str(e)[:100]}")
        return None
    
    def _query_otx_hash(self, hash_value: str) -> Optional[Dict[str, Any]]:
        """Query OTX (AlienVault) for file hash threat intelligence."""
        if not self.otx_key:
            return None
        try:
            # Determine hash type
            hash_type = "FileHash-SHA256" if len(hash_value) == 64 else "FileHash-MD5" if len(hash_value) == 32 else "FileHash-SHA1"
            url = f"https://otx.alienvault.com/api/v1/indicators/{hash_type}/{hash_value}/general"
            headers = {"X-OTX-API-KEY": self.otx_key, "Accept": "application/json"}
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                pulse_info = data.get("pulse_info", {})
                pulses = pulse_info.get("pulses", [])
                pulse_count = len(pulses)
                
                # Limit pulse data
                pulse_data = []
                for pulse in pulses[:5]:
                    pulse_data.append({
                        "id": pulse.get("id"),
                        "name": pulse.get("name", "")[:100],
                        "description": pulse.get("description", "")[:200] if pulse.get("description") else ""
                    })
                
                return {
                    "pulse_count": pulse_count,
                    "pulses": pulse_data,
                    "file_type": data.get("file_type", "")[:50] if data.get("file_type") else ""
                }
            elif response.status_code == 404:
                return None
            elif response.status_code == 403:
                print(f"[THREAT_INTEL] OTX API key invalid or rate limited")
                return None
        except requests.exceptions.Timeout:
            print(f"[THREAT_INTEL] OTX hash query timeout for {hash_value[:16]}...")
        except requests.exceptions.RequestException as e:
            print(f"[THREAT_INTEL] OTX hash query error: {str(e)[:100]}")
        except (KeyError, ValueError, TypeError) as e:
            print(f"[THREAT_INTEL] OTX hash response parsing error: {str(e)[:100]}")
        except Exception as e:
            print(f"[THREAT_INTEL] OTX hash query unexpected error: {str(e)[:100]}")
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

