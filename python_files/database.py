"""
database.py
SQLAlchemy database setup and session management for DONNA AI.
Supports PostgreSQL (production) and SQLite (development).
"""

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import NullPool, QueuePool
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)

# Initialize SQLAlchemy
db = SQLAlchemy()

# Flask-Migrate (optional)
try:
    from flask_migrate import Migrate
    migrate = Migrate()
    MIGRATE_AVAILABLE = True
except ImportError:
    migrate = None
    MIGRATE_AVAILABLE = False
    logger.warning("Flask-Migrate not available - migrations disabled")

# Session management
_session_factory = None
_engine = None


def init_db(app):
    """Initialize database with Flask app."""
    global _engine, _session_factory
    
    try:
        db.init_app(app)
        if MIGRATE_AVAILABLE and migrate:
            migrate.init_app(app, db)
        
        # Create engine with connection pooling
        database_url = app.config.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///donna_ai.db')
        
        # Configure connection pool based on database type
        if database_url.startswith('postgresql'):
            # PostgreSQL connection pooling
            try:
                _engine = create_engine(
                    database_url,
                    poolclass=QueuePool,
                    pool_size=10,
                    max_overflow=20,
                    pool_pre_ping=True,  # Verify connections before using
                    pool_recycle=3600,   # Recycle connections after 1 hour
                    echo=app.config.get('DEBUG', False)
                )
            except Exception as e:
                logger.error(f"PostgreSQL connection failed: {e}")
                logger.warning("Falling back to SQLite")
                database_url = 'sqlite:///donna_ai.db'
                _engine = create_engine(
                    database_url,
                    poolclass=NullPool,
                    connect_args={'check_same_thread': False},
                    echo=app.config.get('DEBUG', False)
                )
        else:
            # SQLite (development)
            _engine = create_engine(
                database_url,
                poolclass=NullPool,  # SQLite doesn't need connection pooling
                connect_args={'check_same_thread': False},
                echo=app.config.get('DEBUG', False)
            )
        
        _session_factory = sessionmaker(bind=_engine)
        
        # Create tables - import all models first to ensure relationships are defined
        with app.app_context():
            # Update JSON type based on database BEFORE importing models
            try:
                import python_files.models as models_module
                db_url = app.config.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///donna_ai.db')
                if db_url.startswith('postgresql'):
                    from sqlalchemy.dialects.postgresql import JSONB
                    models_module.JSON_TYPE = JSONB
                    logger.debug("Using JSONB for PostgreSQL")
                else:
                    from sqlalchemy import JSON
                    models_module.JSON_TYPE = JSON
                    logger.debug("Using JSON for SQLite")
            except Exception as json_error:
                logger.warning(f"Could not update JSON type: {json_error}")
            
            # Import all models to ensure relationships are resolved
            try:
                from python_files.models import SearchRecord, Entity, Annotation, ScheduledScan
                # Force relationship resolution
                _ = SearchRecord.__table__
            except Exception as model_error:
                logger.warning(f"Model import during table creation: {model_error}")
            
            # Drop and recreate tables if schema changed (development only)
            # In production, use migrations instead
            if app.config.get('DEBUG', False):
                try:
                    db.drop_all()  # Drop all tables
                    logger.info("Dropped existing tables (DEBUG mode)")
                except Exception as drop_error:
                    logger.warning(f"Could not drop tables: {drop_error}")
            
            db.create_all()  # Create all tables with current schema
            logger.info("Database initialized successfully")
        
        return db
    except Exception as e:
        logger.error(f"Database initialization error: {e}", exc_info=True)
        raise


@contextmanager
def get_db_session():
    """Get a database session with automatic cleanup."""
    session = scoped_session(_session_factory)()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Database session error: {e}")
        raise
    finally:
        session.close()


def get_db():
    """Get database instance."""
    return db

