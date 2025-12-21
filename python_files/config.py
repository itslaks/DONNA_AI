"""
config.py
Central configuration for DONNA AI OSINT Platform.

Provides a single place to manage environment-specific settings.
"""

import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    # Core
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
    TESTING = False

    # Redis / RQ
    REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    RQ_QUEUE_NAME = os.environ.get("RQ_QUEUE_NAME", "donna_searches")

    # Socket.IO
    SOCKETIO_MESSAGE_QUEUE = os.environ.get("SOCKETIO_MESSAGE_QUEUE")

    # Security
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.environ.get("SESSION_COOKIE_SAMESITE", "Lax")

    # Session configuration
    PERMANENT_SESSION_LIFETIME = 86400  # 24 hours in seconds

    # Database (placeholder – models.py can hook into this)
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///donna_ai.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # AI provider configuration
    # Gemini (Cloud LLM)
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-pro-preview")
    
    # Ollama (Local LLM)
    OLLAMA_ENDPOINT = os.environ.get("OLLAMA_ENDPOINT", "http://localhost:11434")
    OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
    
    # AI Provider Mode: 'cloud' (Gemini with Ollama fallback) or 'local' (Ollama only)
    AI_PROVIDER_MODE = os.environ.get("AI_PROVIDER_MODE", "cloud").lower()

    # Scraping behavior
    MAX_CONCURRENT_WORKERS = int(os.environ.get("MAX_CONCURRENT_WORKERS", "16"))  # Increased default
    REQUEST_TIMEOUT_SECONDS = int(os.environ.get("REQUEST_TIMEOUT_SECONDS", "25"))  # Optimized timeout
    USER_AGENT_ROTATION = True
    
    # Performance settings
    ENABLE_CACHING = os.environ.get("ENABLE_CACHING", "1") == "1"
    CACHE_TTL_SEARCH = int(os.environ.get("CACHE_TTL_SEARCH", "1800"))  # 30 minutes
    CACHE_TTL_SCRAPE = int(os.environ.get("CACHE_TTL_SCRAPE", "7200"))  # 2 hours
    MAX_CACHE_SIZE = int(os.environ.get("MAX_CACHE_SIZE", "1000"))
    
    # Advanced features
    ENABLE_QUERY_EXPANSION = os.environ.get("ENABLE_QUERY_EXPANSION", "1") == "1"
    ENABLE_ENTITY_RELATIONSHIPS = os.environ.get("ENABLE_ENTITY_RELATIONSHIPS", "1") == "1"
    ENABLE_PERFORMANCE_MONITORING = os.environ.get("ENABLE_PERFORMANCE_MONITORING", "1") == "1"

    # Tor configuration
    TOR_ENABLED = os.environ.get("TOR_ENABLED", "1") == "1"
    TOR_SOCKS_PORT = int(os.environ.get("TOR_SOCKS_PORT", "9050"))
    TOR_CONTROL_PORT = int(os.environ.get("TOR_CONTROL_PORT", "9051"))

    # Search limits
    DEFAULT_DARK_WEB_LIMIT = int(os.environ.get("DEFAULT_DARK_WEB_LIMIT", "25"))
    DEFAULT_SURFACE_WEB_LIMIT = int(os.environ.get("DEFAULT_SURFACE_WEB_LIMIT", "40"))
    
    # Deep Web API Keys (optional)
    SHODAN_API_KEY = os.environ.get("SHODAN_API_KEY")
    VIRUSTOTAL_API_KEY = os.environ.get("VIRUSTOTAL_API_KEY")
    CENSYS_API_ID = os.environ.get("CENSYS_API_ID")
    CENSYS_SECRET = os.environ.get("CENSYS_SECRET")
    GREYNOISE_API_KEY = os.environ.get("GREYNOISE_API_KEY")
    HIBP_API_KEY = os.environ.get("HIBP_API_KEY")
    
    # Machine Learning
    ENABLE_ML_RELEVANCE = os.environ.get("ENABLE_ML_RELEVANCE", "1") == "1"
    ML_MODEL_PATH = os.environ.get("ML_MODEL_PATH", "models/relevance_model.pkl")
    
    # Threat Intelligence
    ENABLE_THREAT_INTEL = os.environ.get("ENABLE_THREAT_INTEL", "1") == "1"
    ABUSEIPDB_API_KEY = os.environ.get("ABUSEIPDB_API_KEY")
    
    # Real-time Collaboration
    ENABLE_COLLABORATION = os.environ.get("ENABLE_COLLABORATION", "1") == "1"


class TestConfig(Config):
    """Testing configuration."""
    TESTING = True
    DEBUG = True
    REDIS_URL = "redis://localhost:6379/1"  # Separate DB for tests
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    TOR_ENABLED = False


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Strict"
    
    # In production, ensure these are set
    @classmethod
    def validate(cls):
        """Validate production config."""
        if cls.SECRET_KEY == "dev-secret-key-change-me":
            raise ValueError("SECRET_KEY must be set in production!")
        if not cls.GEMINI_API_KEY and cls.AI_PROVIDER_MODE == "cloud":
            print("WARNING: GEMINI_API_KEY not set. AI will fallback to local mode.")


# Config selector
config_by_name = {
    'development': Config,
    'testing': TestConfig,
    'production': ProductionConfig,
    'default': Config
}


def get_config(config_name: str = None) -> type:
    """Get configuration class by name."""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    return config_by_name.get(config_name, Config)