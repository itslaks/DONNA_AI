"""
validators.py
Production-grade input validation and sanitization for DONNA AI.
"""

import re
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse


class ValidationError(Exception):
    """Custom validation error."""
    pass


def validate_search_query(query: str, max_length: int = 500) -> str:
    """
    Validate and sanitize search query.
    
    Args:
        query: Search query string
        max_length: Maximum allowed length
        
    Returns:
        Sanitized query string
        
    Raises:
        ValidationError: If query is invalid
    """
    if not query:
        raise ValidationError("Search query cannot be empty")
    
    if not isinstance(query, str):
        raise ValidationError("Search query must be a string")
    
    # Trim whitespace
    query = query.strip()
    
    if len(query) < 2:
        raise ValidationError("Search query must be at least 2 characters")
    
    if len(query) > max_length:
        raise ValidationError(f"Search query exceeds maximum length of {max_length} characters")
    
    # Remove potentially dangerous characters but keep most unicode
    # Allow letters, numbers, spaces, and common punctuation
    sanitized = re.sub(r'[^\w\s\-.,!?@#$%&*()+=:;/]', '', query)
    
    if len(sanitized) < 2:
        raise ValidationError("Search query contains invalid characters")
    
    return sanitized


def validate_search_mode(mode: str) -> str:
    """
    Validate search mode.
    
    Args:
        mode: Search mode string
        
    Returns:
        Validated mode string
        
    Raises:
        ValidationError: If mode is invalid
    """
    valid_modes = ['surface', 'dark', 'both']
    
    if not mode:
        raise ValidationError("Search mode is required")
    
    mode = mode.lower().strip()
    
    if mode not in valid_modes:
        raise ValidationError(f"Invalid search mode. Must be one of: {', '.join(valid_modes)}")
    
    return mode


def validate_search_id(search_id: str) -> str:
    """
    Validate search ID format.
    
    Args:
        search_id: Search ID string (UUID format)
        
    Returns:
        Validated search ID
        
    Raises:
        ValidationError: If search ID is invalid
    """
    if not search_id:
        raise ValidationError("Search ID is required")
    
    # UUID format validation
    uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    
    if not re.match(uuid_pattern, search_id, re.IGNORECASE):
        raise ValidationError("Invalid search ID format")
    
    return search_id


def validate_url(url: str) -> str:
    """
    Validate and sanitize URL.
    
    Args:
        url: URL string
        
    Returns:
        Validated URL
        
    Raises:
        ValidationError: If URL is invalid
    """
    if not url:
        raise ValidationError("URL cannot be empty")
    
    try:
        parsed = urlparse(url)
        
        # Only allow http and https
        if parsed.scheme not in ['http', 'https']:
            raise ValidationError("URL must use http or https protocol")
        
        if not parsed.netloc:
            raise ValidationError("URL must have a valid domain")
        
        # Check for dangerous patterns
        dangerous_patterns = [
            r'javascript:',
            r'data:',
            r'vbscript:',
            r'file:',
            r'<script',
        ]
        
        url_lower = url.lower()
        for pattern in dangerous_patterns:
            if re.search(pattern, url_lower):
                raise ValidationError("URL contains potentially dangerous content")
        
        return url
        
    except Exception as e:
        if isinstance(e, ValidationError):
            raise
        raise ValidationError(f"Invalid URL format: {str(e)}")


def validate_export_format(format_type: str) -> str:
    """
    Validate export format.
    
    Args:
        format_type: Export format string
        
    Returns:
        Validated format string
        
    Raises:
        ValidationError: If format is invalid
    """
    valid_formats = ['pdf', 'json', 'markdown', 'csv', 'xml', 'html', 'excel', 'xlsx', 'yaml']
    
    if not format_type:
        raise ValidationError("Export format is required")
    
    format_type = format_type.lower().strip()
    
    if format_type not in valid_formats:
        raise ValidationError(f"Invalid export format. Must be one of: {', '.join(valid_formats)}")
    
    return format_type


def validate_limit(limit: Any, max_limit: int = 100, default: int = 50) -> int:
    """
    Validate limit parameter.
    
    Args:
        limit: Limit value
        max_limit: Maximum allowed limit
        default: Default value if limit is None
        
    Returns:
        Validated limit integer
        
    Raises:
        ValidationError: If limit is invalid
    """
    if limit is None:
        return default
    
    try:
        limit = int(limit)
    except (ValueError, TypeError):
        raise ValidationError("Limit must be a valid integer")
    
    if limit < 1:
        raise ValidationError("Limit must be greater than 0")
    
    if limit > max_limit:
        raise ValidationError(f"Limit cannot exceed {max_limit}")
    
    return limit


def sanitize_string(text: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize string input.
    
    Args:
        text: Input string
        max_length: Optional maximum length
        
    Returns:
        Sanitized string
    """
    if not isinstance(text, str):
        return str(text) if text else ""
    
    # Remove null bytes and control characters (except newlines and tabs)
    sanitized = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', text)
    
    # Trim whitespace
    sanitized = sanitized.strip()
    
    # Apply length limit if specified
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized


def validate_ai_action(action: str, source: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    """
    Validate AI action request.
    
    Args:
        action: Action type
        source: Source data dictionary
        
    Returns:
        Tuple of (validated_action, validated_source)
        
    Raises:
        ValidationError: If validation fails
    """
    valid_actions = ['summarize', 'elaborate', 'simplify', 'keypoints', 'explain']
    
    if not action:
        raise ValidationError("Action is required")
    
    action = action.lower().strip()
    
    if action not in valid_actions:
        raise ValidationError(f"Invalid action. Must be one of: {', '.join(valid_actions)}")
    
    if not source:
        raise ValidationError("Source data is required")
    
    if not isinstance(source, dict):
        raise ValidationError("Source must be a dictionary")
    
    # Validate and sanitize source fields
    validated_source = {
        'title': sanitize_string(source.get('title', ''), max_length=500),
        'snippet': sanitize_string(source.get('snippet', ''), max_length=5000),
        'url': validate_url(source.get('url', '')) if source.get('url') else ''
    }
    
    return action, validated_source

