#utils.py
import os
import json
import re
import hashlib
from datetime import datetime, timedelta
from io import BytesIO
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse, urljoin, urlunparse
import zipfile

def timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def make_zip(files: dict):
    """
    files: dict mapping filename -> bytes
    returns BytesIO containing zip
    """
    buf = BytesIO()
    with zipfile.ZipFile(buf, mode='w', compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            if isinstance(data, str):
                data = data.encode('utf-8')
            zf.writestr(name, data)
    buf.seek(0)
    return buf

def safe_json_dumps(obj):
    return json.dumps(obj, indent=2, default=str)

# ---------------------------
# URL Utilities
# ---------------------------
def normalize_url(url: str) -> str:
    """Normalize URL by removing fragments, normalizing scheme, etc."""
    if not url:
        return ""
    try:
        parsed = urlparse(url)
        # Remove fragment
        normalized = urlunparse((
            parsed.scheme or 'http',
            parsed.netloc.lower(),
            parsed.path.rstrip('/') or '/',
            parsed.params,
            parsed.query,
            ''  # Remove fragment
        ))
        return normalized
    except Exception:
        return url

def is_valid_url(url: str) -> bool:
    """Check if URL is valid."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def extract_domain(url: str) -> Optional[str]:
    """Extract domain from URL."""
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except Exception:
        return None

def is_onion_url(url: str) -> bool:
    """Check if URL is a .onion address."""
    try:
        parsed = urlparse(url)
        return '.onion' in parsed.netloc.lower()
    except Exception:
        return False

# ---------------------------
# Text Processing Utilities
# ---------------------------
def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove control characters
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    return text.strip()

def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """Truncate text to max length."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def extract_keywords(text: str, min_length: int = 3, max_keywords: int = 50) -> List[str]:
    """Extract keywords from text."""
    if not text:
        return []
    # Simple keyword extraction (can be enhanced with NLP)
    words = re.findall(r'\b[a-zA-Z]{%d,}\b' % min_length, text.lower())
    # Count frequency
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    # Sort by frequency and return top keywords
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, _ in sorted_words[:max_keywords]]

# ---------------------------
# Data Validation Utilities
# ---------------------------
def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_ip(ip: str) -> bool:
    """Validate IP address format."""
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    try:
        parts = ip.split('.')
        return all(0 <= int(part) <= 255 for part in parts)
    except Exception:
        return False

def validate_domain(domain: str) -> bool:
    """Validate domain format."""
    pattern = r'^([a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$'
    return bool(re.match(pattern, domain.lower()))

# ---------------------------
# Hash Utilities
# ---------------------------
def hash_string(text: str, algorithm: str = 'md5') -> str:
    """Hash a string using specified algorithm."""
    if algorithm == 'md5':
        return hashlib.md5(text.encode('utf-8')).hexdigest()
    elif algorithm == 'sha256':
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
    elif algorithm == 'sha1':
        return hashlib.sha1(text.encode('utf-8')).hexdigest()
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

def hash_url(url: str) -> str:
    """Create a hash of URL for caching/fingerprinting."""
    return hash_string(normalize_url(url), 'sha256')

# ---------------------------
# Time Utilities
# ---------------------------
def format_timestamp(ts: Optional[float] = None, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format timestamp to readable string."""
    if ts is None:
        dt = datetime.now()
    else:
        dt = datetime.fromtimestamp(ts)
    return dt.strftime(format_str)

def time_ago(ts: float) -> str:
    """Get human-readable time ago string."""
    delta = datetime.now() - datetime.fromtimestamp(ts)
    if delta.days > 365:
        years = delta.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif delta.days > 30:
        months = delta.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif delta.days > 0:
        return f"{delta.days} day{'s' if delta.days > 1 else ''} ago"
    elif delta.seconds > 3600:
        hours = delta.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif delta.seconds > 60:
        minutes = delta.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"

# ---------------------------
# Data Structure Utilities
# ---------------------------
def deduplicate_list(items: List[Any], key_func: Optional[callable] = None) -> List[Any]:
    """Remove duplicates from list, optionally using key function."""
    if key_func is None:
        seen = set()
        result = []
        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)
        return result
    else:
        seen = set()
        result = []
        for item in items:
            key = key_func(item)
            if key not in seen:
                seen.add(key)
                result.append(item)
        return result

def merge_dicts(*dicts: Dict) -> Dict:
    """Merge multiple dictionaries."""
    result = {}
    for d in dicts:
        result.update(d)
    return result

def safe_get(data: Dict, *keys, default: Any = None) -> Any:
    """Safely get nested dictionary value."""
    result = data
    for key in keys:
        if isinstance(result, dict):
            result = result.get(key)
            if result is None:
                return default
        else:
            return default
    return result if result is not None else default
