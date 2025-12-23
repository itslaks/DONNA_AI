"""
auth.py
Authentication and authorization system for DONNA AI.
Implements secure user management with Flask-Login.
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional
from flask import session, request, jsonify, g, current_app
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import logging

from python_files.database import db

logger = logging.getLogger(__name__)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.session_protection = 'strong'


class User(UserMixin, db.Model):
    """User model for authentication."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # User metadata
    full_name = db.Column(db.String(200))
    role = db.Column(db.String(50), default='user')  # user, admin, analyst
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    last_activity = db.Column(db.DateTime)
    
    # API access
    api_key = db.Column(db.String(64), unique=True, index=True)
    api_key_created = db.Column(db.DateTime)
    
    # Relationships removed - authentication removed
    
    def set_password(self, password: str):
        """Set password hash."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Check password."""
        return check_password_hash(self.password_hash, password)
    
    def generate_api_key(self) -> str:
        """Generate API key for programmatic access."""
        self.api_key = secrets.token_urlsafe(32)
        self.api_key_created = datetime.utcnow()
        return self.api_key
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self) -> dict:
        """Convert user to dictionary."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login."""
    return User.query.get(int(user_id))


def init_auth(app):
    """Initialize authentication system."""
    try:
        # Ensure database is initialized first
        from python_files.database import db
        if db is None:
            raise RuntimeError("Database must be initialized before authentication")
        
        login_manager.init_app(app)
        logger.info("Authentication system initialized")
    except Exception as e:
        logger.error(f"Authentication initialization error: {e}", exc_info=True)
        raise


def login_user_session(username: str, password: str) -> Optional[User]:
    """Authenticate user and create session."""
    user = User.query.filter_by(username=username).first()
    
    if not user or not user.is_active:
        logger.warning(f"Login attempt for inactive/non-existent user: {username}")
        return None
    
    if not user.check_password(password):
        logger.warning(f"Invalid password for user: {username}")
        return None
    
    # Update login timestamp
    user.last_login = datetime.utcnow()
    user.update_activity()
    db.session.commit()
    
    # Create Flask-Login session
    login_user(user, remember=True)
    
    logger.info(f"User logged in: {username}")
    return user


def logout_user_session():
    """Logout current user."""
    if current_user.is_authenticated:
        username = current_user.username
        logout_user()
        logger.info(f"User logged out: {username}")


def require_auth(f):
    """Decorator to require authentication."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        # Update user activity
        if current_user.is_authenticated:
            current_user.update_activity()
        return f(*args, **kwargs)
    return decorated_function


def require_role(*roles):
    """Decorator to require specific role(s)."""
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if current_user.role not in roles:
                if request.path.startswith('/api/'):
                    return jsonify({'error': 'Insufficient permissions'}), 403
                return "Access denied", 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def get_current_user_id() -> Optional[int]:
    """Get current user ID."""
    if current_user.is_authenticated:
        return current_user.id
    return None


def create_user(username: str, email: str, password: str, role: str = 'user', full_name: str = None) -> User:
    """Create a new user."""
    if User.query.filter_by(username=username).first():
        raise ValueError(f"Username '{username}' already exists")
    
    if User.query.filter_by(email=email).first():
        raise ValueError(f"Email '{email}' already exists")
    
    user = User(
        username=username,
        email=email,
        full_name=full_name,
        role=role,
        is_active=True,
        is_verified=False
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    logger.info(f"User created: {username}")
    return user


def verify_api_key(api_key: str) -> Optional[User]:
    """Verify API key and return user."""
    if not api_key:
        return None
    
    user = User.query.filter_by(api_key=api_key, is_active=True).first()
    if user:
        user.update_activity()
    return user


def api_auth_required(f):
    """Decorator for API key authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check for API key in header
        api_key = request.headers.get('X-API-Key') or request.args.get('api_key')
        
        if api_key:
            user = verify_api_key(api_key)
            if user:
                g.current_user = user
                g.api_authenticated = True
                return f(*args, **kwargs)
        
        # Fall back to session authentication
        if current_user.is_authenticated:
            g.current_user = current_user
            g.api_authenticated = False
            return f(*args, **kwargs)
        
        # No authentication
        return jsonify({'error': 'Authentication required'}), 401
    
    return decorated_function

