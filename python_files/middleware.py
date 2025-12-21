"""
middleware.py
Production-grade middleware for DONNA AI.
Includes rate limiting, request validation, and security measures.
"""

import time
from functools import wraps
from typing import Dict, Optional
from flask import request, jsonify, g, current_app
import logging

logger = logging.getLogger(__name__)

# Simple in-memory rate limiter (for production, use Redis)
_rate_limit_store: Dict[str, list] = {}


def rate_limit(max_requests: int = 60, window_seconds: int = 60, per: Optional[str] = None):
    """
    Simple rate limiting decorator.
    
    Args:
        max_requests: Maximum number of requests
        window_seconds: Time window in seconds
        per: Rate limit per 'ip' or 'user' (default: 'ip')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get identifier (IP or user ID)
            if per == 'user':
                identifier = getattr(g, 'user_id', None) or request.remote_addr
            else:
                identifier = request.headers.get('X-Forwarded-For', request.remote_addr)
            
            if not identifier:
                identifier = 'unknown'
            
            # Clean old entries
            current_time = time.time()
            if identifier in _rate_limit_store:
                _rate_limit_store[identifier] = [
                    req_time for req_time in _rate_limit_store[identifier]
                    if current_time - req_time < window_seconds
                ]
            else:
                _rate_limit_store[identifier] = []
            
            # Check rate limit
            if len(_rate_limit_store[identifier]) >= max_requests:
                logger.warning(f"Rate limit exceeded for {identifier}")
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'message': f'Too many requests. Maximum {max_requests} requests per {window_seconds} seconds.',
                    'retry_after': window_seconds
                }), 429
            
            # Record request
            _rate_limit_store[identifier].append(current_time)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def validate_json_content_type(f):
    """Ensure request has JSON content type."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.method in ['POST', 'PUT', 'PATCH']:
            if not request.is_json:
                return jsonify({
                    'error': 'Content-Type must be application/json'
                }), 400
        return f(*args, **kwargs)
    return decorated_function


def log_request(f):
    """Log all requests with timing."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        
        logger.info(
            f"Request: {request.method} {request.path} from {client_ip}"
        )
        
        try:
            result = f(*args, **kwargs)
            duration = time.time() - start_time
            
            # Log slow requests
            if duration > 1.0:
                logger.warning(
                    f"Slow request: {request.method} {request.path} took {duration:.2f}s"
                )
            
            return result
        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                f"Request failed: {request.method} {request.path} after {duration:.2f}s: {e}",
                exc_info=True
            )
            raise
    return decorated_function

