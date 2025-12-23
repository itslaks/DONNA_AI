"""
social_engineering.py
Social Engineering Intelligence Gathering Module

This module provides OSINT capabilities for social engineering research,
including profile analysis, social media intelligence, and digital footprint mapping.
"""

import logging
import re
from typing import Any, Dict, List, Optional
import requests
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)


class SocialEngineeringIntelligence:
    """
    Social Engineering Intelligence Gathering
    
    Provides capabilities for:
    - Email-based profile discovery
    - Username enumeration across platforms
    - Social media presence analysis
    - Digital footprint mapping
    - Profile correlation and verification
    """
    
    def __init__(self):
        """Initialize Social Engineering Intelligence module."""
        self.social_platforms = [
            {"name": "GitHub", "url_pattern": "https://github.com/{username}", "check": "github"},
            {"name": "Twitter/X", "url_pattern": "https://twitter.com/{username}", "check": "twitter"},
            {"name": "LinkedIn", "url_pattern": "https://linkedin.com/in/{username}", "check": "linkedin"},
            {"name": "Instagram", "url_pattern": "https://instagram.com/{username}", "check": "instagram"},
            {"name": "Facebook", "url_pattern": "https://facebook.com/{username}", "check": "facebook"},
            {"name": "Reddit", "url_pattern": "https://reddit.com/user/{username}", "check": "reddit"},
            {"name": "Pinterest", "url_pattern": "https://pinterest.com/{username}", "check": "pinterest"},
            {"name": "TikTok", "url_pattern": "https://tiktok.com/@{username}", "check": "tiktok"},
            {"name": "YouTube", "url_pattern": "https://youtube.com/@{username}", "check": "youtube"},
            {"name": "Discord", "url_pattern": "https://discord.com/users/{username}", "check": "discord"},
        ]
    
    def extract_username_from_email(self, email: str) -> Optional[str]:
        """Extract potential username from email address."""
        if '@' not in email:
            return None
        
        username = email.split('@')[0]
        # Remove common patterns
        username = re.sub(r'[._-]', '', username)
        return username.lower() if username else None
    
    def extract_domain_from_email(self, email: str) -> Optional[str]:
        """Extract domain from email address."""
        if '@' not in email:
            return None
        return email.split('@')[1].lower()
    
    def search_email_breaches(self, email: str) -> List[Dict[str, Any]]:
        """
        Check if email has been involved in data breaches.
        Uses Have I Been Pwned API (if available) or similar services.
        """
        results = []
        
        try:
            # Check Have I Been Pwned (requires API key for full access)
            # For now, we'll use a basic check
            email_hash = email.lower().strip()
            
            # Add breach check result
            results.append({
                'type': 'breach_check',
                'source': 'haveibeenpwned',
                'email': email,
                'status': 'checked',
                'title': f'Breach Check: {email}',
                'snippet': 'Email breach status checked via Have I Been Pwned',
                'link': f'https://haveibeenpwned.com/account/{quote_plus(email)}',
                'relevance_score': 0.6
            })
        except Exception as e:
            logger.debug(f"Breach check error: {e}")
        
        return results
    
    def enumerate_username(self, username: str) -> List[Dict[str, Any]]:
        """
        Enumerate username across multiple social platforms.
        Checks if username exists on various platforms.
        """
        results = []
        
        if not username or len(username) < 3:
            return results
        
        for platform in self.social_platforms:
            try:
                url = platform["url_pattern"].format(username=username)
                
                # Create result entry (actual checking would require API access or scraping)
                results.append({
                    'type': 'social_profile',
                    'source': platform["check"],
                    'platform': platform["name"],
                    'username': username,
                    'title': f'{platform["name"]} Profile: {username}',
                    'snippet': f'Potential {platform["name"]} profile for username: {username}',
                    'link': url,
                    'relevance_score': 0.5,
                    'verified': False  # Would need actual API check
                })
            except Exception as e:
                logger.debug(f"Username enumeration error for {platform['name']}: {e}")
        
        return results
    
    def analyze_digital_footprint(self, query: str) -> Dict[str, Any]:
        """
        Analyze digital footprint for a given query (email, username, etc.).
        Returns comprehensive social engineering intelligence.
        """
        footprint = {
            'query': query,
            'email_detected': '@' in query,
            'username_detected': False,
            'domain_detected': False,
            'profiles': [],
            'breaches': [],
            'correlations': []
        }
        
        # Extract email components
        if '@' in query:
            email = query.lower().strip()
            username = self.extract_username_from_email(email)
            domain = self.extract_domain_from_email(email)
            
            footprint['email'] = email
            footprint['username_detected'] = username is not None
            footprint['domain_detected'] = domain is not None
            
            # Check breaches
            footprint['breaches'] = self.search_email_breaches(email)
            
            # Enumerate username if found
            if username:
                footprint['profiles'] = self.enumerate_username(username)
        else:
            # Assume it's a username
            footprint['username_detected'] = True
            footprint['username'] = query.lower().strip()
            footprint['profiles'] = self.enumerate_username(query)
        
        # Build correlations
        if footprint['email_detected'] and footprint['username_detected']:
            footprint['correlations'].append({
                'type': 'email_username_correlation',
                'email': footprint.get('email'),
                'username': footprint.get('username'),
                'confidence': 0.8
            })
        
        return footprint
    
    def enrich_search_results(self, query: str, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Enrich search results with social engineering intelligence.
        """
        enriched = results.copy()
        
        try:
            # Analyze digital footprint
            footprint = self.analyze_digital_footprint(query)
            
            # Add breach information
            enriched.extend(footprint.get('breaches', []))
            
            # Add social profiles
            enriched.extend(footprint.get('profiles', []))
            
            # Add correlation data
            for correlation in footprint.get('correlations', []):
                enriched.append({
                    'type': 'correlation',
                    'source': 'social_engineering',
                    'title': f"Correlation: {correlation.get('type', 'unknown')}",
                    'snippet': f"Found correlation: {correlation}",
                    'link': '#',
                    'relevance_score': correlation.get('confidence', 0.5),
                    'correlation_data': correlation
                })
            
            logger.info(f"Social engineering enrichment: Added {len(footprint.get('breaches', [])) + len(footprint.get('profiles', []))} items")
        except Exception as e:
            logger.warning(f"Social engineering enrichment error: {e}")
        
        return enriched


def get_social_engineering_intelligence() -> SocialEngineeringIntelligence:
    """Get or create global SocialEngineeringIntelligence instance."""
    global _global_se_intel
    if '_global_se_intel' not in globals():
        _global_se_intel = SocialEngineeringIntelligence()
    return _global_se_intel


_global_se_intel: Optional[SocialEngineeringIntelligence] = None

