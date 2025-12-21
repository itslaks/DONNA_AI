"""
cache_manager.py
Advanced caching layer for performance optimization.
Caches search results, scraped content, and entity extractions.
"""

import hashlib
import json
import time
from typing import Any, Dict, Optional
from collections import OrderedDict
import threading

# Thread-safe cache with LRU eviction
class LRUCache:
    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        """
        LRU Cache with TTL (Time To Live).
        
        Args:
            max_size: Maximum number of items in cache
            ttl: Time to live in seconds (default 1 hour)
        """
        self.max_size = max_size
        self.ttl = ttl
        self.cache: OrderedDict = OrderedDict()
        self.timestamps: Dict[str, float] = {}
        self.lock = threading.RLock()
    
    def _is_expired(self, key: str) -> bool:
        """Check if cache entry is expired."""
        if key not in self.timestamps:
            return True
        return time.time() - self.timestamps[key] > self.ttl
    
    def _evict_lru(self):
        """Evict least recently used item."""
        if self.cache:
            self.cache.popitem(last=False)
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache if not expired."""
        with self.lock:
            if key not in self.cache:
                return None
            
            if self._is_expired(key):
                # Remove expired entry
                self.cache.pop(key, None)
                self.timestamps.pop(key, None)
                return None
            
            # Move to end (most recently used)
            value = self.cache.pop(key)
            self.cache[key] = value
            return value
    
    def set(self, key: str, value: Any):
        """Set item in cache."""
        with self.lock:
            # Remove if exists
            if key in self.cache:
                self.cache.pop(key)
            
            # Evict if at capacity
            while len(self.cache) >= self.max_size:
                self._evict_lru()
            
            self.cache[key] = value
            self.timestamps[key] = time.time()
    
    def clear(self):
        """Clear all cache entries."""
        with self.lock:
            self.cache.clear()
            self.timestamps.clear()
    
    def size(self) -> int:
        """Get current cache size."""
        with self.lock:
            return len(self.cache)


# Global cache instances
_search_cache = LRUCache(max_size=500, ttl=1800)  # 30 minutes
_scrape_cache = LRUCache(max_size=1000, ttl=7200)  # 2 hours
_entity_cache = LRUCache(max_size=500, ttl=3600)  # 1 hour


def _generate_cache_key(prefix: str, *args, **kwargs) -> str:
    """Generate a cache key from arguments."""
    key_data = {
        'args': args,
        'kwargs': sorted(kwargs.items())
    }
    key_str = json.dumps(key_data, sort_keys=True, default=str)
    return f"{prefix}:{hashlib.md5(key_str.encode()).hexdigest()}"


def cache_search_result(query: str, mode: str, results: list):
    """Cache search results."""
    key = _generate_cache_key("search", query=query.lower().strip(), mode=mode)
    _search_cache.set(key, results)
    print(f"[CACHE] Cached search results for: {query[:50]}")


def get_cached_search_result(query: str, mode: str) -> Optional[list]:
    """Get cached search results."""
    key = _generate_cache_key("search", query=query.lower().strip(), mode=mode)
    result = _search_cache.get(key)
    if result:
        print(f"[CACHE] Cache hit for: {query[:50]}")
    return result


def cache_scraped_content(url: str, content: str):
    """Cache scraped content."""
    key = _generate_cache_key("scrape", url=url)
    _scrape_cache.set(key, content)
    print(f"[CACHE] Cached content for: {url[:60]}")


def get_cached_scraped_content(url: str) -> Optional[str]:
    """Get cached scraped content."""
    key = _generate_cache_key("scrape", url=url)
    return _scrape_cache.get(key)


def cache_entities(content_hash: str, entities: Dict[str, Any]):
    """Cache extracted entities."""
    key = _generate_cache_key("entities", content_hash=content_hash)
    _entity_cache.set(key, entities)


def get_cached_entities(content_hash: str) -> Optional[Dict[str, Any]]:
    """Get cached entities."""
    key = _generate_cache_key("entities", content_hash=content_hash)
    return _entity_cache.get(key)


def get_cache_stats() -> Dict[str, Any]:
    """Get cache statistics."""
    return {
        'search_cache': {
            'size': _search_cache.size(),
            'max_size': _search_cache.max_size,
            'ttl': _search_cache.ttl
        },
        'scrape_cache': {
            'size': _scrape_cache.size(),
            'max_size': _scrape_cache.max_size,
            'ttl': _scrape_cache.ttl
        },
        'entity_cache': {
            'size': _entity_cache.size(),
            'max_size': _entity_cache.max_size,
            'ttl': _entity_cache.ttl
        }
    }


def clear_all_caches():
    """Clear all caches."""
    _search_cache.clear()
    _scrape_cache.clear()
    _entity_cache.clear()
    print("[CACHE] All caches cleared")

