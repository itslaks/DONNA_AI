"""
connection_pool.py
HTTP connection pooling for improved performance.
Reuses connections to reduce overhead.
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Optional, Dict
import threading

# Global session pool
_session_pool: Dict[str, requests.Session] = {}
_pool_lock = threading.RLock()


def get_session(use_tor: bool = False, tor_client=None) -> requests.Session:
    """
    Get or create a requests Session with connection pooling.
    
    Args:
        use_tor: Whether to use Tor proxy
        tor_client: Tor client instance if using Tor
        
    Returns:
        Configured requests Session
    """
    pool_key = f"tor_{id(tor_client)}" if use_tor else "default"
    
    with _pool_lock:
        if pool_key not in _session_pool:
            session = requests.Session()
            
            # Configure retry strategy
            retry_strategy = Retry(
                total=3,
                backoff_factor=0.3,
                status_forcelist=[429, 500, 502, 503, 504],
                allowed_methods=["GET", "POST"]
            )
            
            adapter = HTTPAdapter(
                max_retries=retry_strategy,
                pool_connections=10,
                pool_maxsize=20,
                pool_block=False
            )
            
            session.mount("http://", adapter)
            session.mount("https://", adapter)
            
            # Configure proxies if using Tor
            if use_tor and tor_client:
                proxies = tor_client.get_proxies()
                if proxies:
                    session.proxies.update(proxies)
            
            _session_pool[pool_key] = session
        
        return _session_pool[pool_key]


def clear_session_pool():
    """Clear all sessions from pool."""
    with _pool_lock:
        for session in _session_pool.values():
            session.close()
        _session_pool.clear()

