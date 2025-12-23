"""
models.py
SQLAlchemy data models for DONNA AI searches and intelligence data.
Replaces in-memory storage with persistent database.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
import json
from sqlalchemy import Column, String, Integer, DateTime, Text, JSON, ForeignKey, Boolean, Float, Index
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

# Import db - will be initialized in database.py
try:
    from python_files.database import db
    if db is None:
        raise ImportError("Database not initialized")
except (ImportError, AttributeError):
    # Fallback if database not initialized yet
    from flask_sqlalchemy import SQLAlchemy
    db = SQLAlchemy()

# Use JSON for SQLite, JSONB for PostgreSQL
# Default to JSON (works with SQLite)
# Will be updated in database.py based on actual database type
from sqlalchemy import JSON
JSON_TYPE = JSON


class SearchRecord(db.Model):
    """Search record model - stores all search operations."""
    __tablename__ = 'search_records'
    
    id = db.Column(db.String(36), primary_key=True)  # UUID string
    user_id = db.Column(db.Integer, nullable=True, index=True)  # Authentication removed - kept for backward compatibility
    
    # Search parameters
    query = db.Column(db.Text, nullable=False, index=True)
    mode = db.Column(db.String(20), nullable=False, index=True)  # 'dark', 'surface', 'both'
    
    # Status tracking
    status = db.Column(db.String(20), default='queued', index=True)  # queued, running, completed, failed, cancelled
    progress = db.Column(db.Integer, default=0)  # 0-100
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime, index=True)
    
    # Results and errors
    result = db.Column(JSON_TYPE, nullable=True)  # Full search results
    error = db.Column(db.Text, nullable=True)
    error_details = db.Column(JSON_TYPE, nullable=True)
    
    # Metadata
    advanced_options = db.Column(JSON_TYPE, nullable=True)
    performance_metrics = db.Column(JSON_TYPE, nullable=True)
    
    # Statistics
    total_results = db.Column(db.Integer, default=0)
    dark_web_results = db.Column(db.Integer, default=0)
    surface_web_results = db.Column(db.Integer, default=0)
    
    # Relationships
    entities = relationship('Entity', backref='search', lazy='dynamic', cascade='all, delete-orphan')
    annotations = relationship('Annotation', backref='search', lazy='dynamic', cascade='all, delete-orphan')
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
        Index('idx_status_created', 'status', 'created_at'),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'query': self.query,
            'mode': self.mode,
            'status': self.status,
            'progress': self.progress,
            'created_at': self.created_at.isoformat() + 'Z' if self.created_at else None,
            'started_at': self.started_at.isoformat() + 'Z' if self.started_at else None,
            'completed_at': self.completed_at.isoformat() + 'Z' if self.completed_at else None,
            'total_results': self.total_results,
            'dark_web_results': self.dark_web_results,
            'surface_web_results': self.surface_web_results,
        }
    
    def to_full_dict(self) -> Dict[str, Any]:
        """Convert to dictionary with full results."""
        data = self.to_dict()
        if self.result:
            data['result'] = self.result
        if self.error:
            data['error'] = self.error
        if self.error_details:
            data['error_details'] = self.error_details
        if self.performance_metrics:
            data['performance_metrics'] = self.performance_metrics
        return data
    
    def __repr__(self):
        return f'<SearchRecord {self.id[:8]}... {self.status}>'


class Entity(db.Model):
    """Extracted entities from search results (IPs, domains, emails, etc.)."""
    __tablename__ = 'entities'
    
    id = db.Column(db.Integer, primary_key=True)
    search_id = db.Column(db.String(36), db.ForeignKey('search_records.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, nullable=True, index=True)  # Authentication removed - kept for backward compatibility
    
    # Entity data
    entity_type = db.Column(db.String(50), nullable=False, index=True)  # ip, domain, email, credential, etc.
    value = db.Column(db.Text, nullable=False, index=True)
    context = db.Column(db.Text, nullable=True)
    
    # Threat intelligence
    threat_score = db.Column(db.Float, default=0.0, index=True)
    confidence = db.Column(db.Float, default=0.0)
    is_masked = db.Column(db.Boolean, default=False)
    
    # Metadata
    source_url = db.Column(db.Text, nullable=True)
    extracted_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    entity_metadata = db.Column(JSON_TYPE, nullable=True)  # Renamed from 'metadata' (reserved in SQLAlchemy)
    
    # Relationships
    relationships = relationship('EntityRelationship', foreign_keys='EntityRelationship.entity1_id', backref='entity1', lazy='dynamic')
    
    __table_args__ = (
        Index('idx_entity_type_value', 'entity_type', 'value'),
        Index('idx_threat_score', 'threat_score', 'extracted_at'),
    )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'entity_type': self.entity_type,
            'value': self.value if not self.is_masked else '***MASKED***',
            'context': self.context,
            'threat_score': self.threat_score,
            'confidence': self.confidence,
            'source_url': self.source_url,
            'extracted_at': self.extracted_at.isoformat() + 'Z' if self.extracted_at else None,
        }


class EntityRelationship(db.Model):
    """Relationships between entities."""
    __tablename__ = 'entity_relationships'
    
    id = db.Column(db.Integer, primary_key=True)
    entity1_id = db.Column(db.Integer, db.ForeignKey('entities.id'), nullable=False, index=True)
    entity2_id = db.Column(db.Integer, db.ForeignKey('entities.id'), nullable=False, index=True)
    
    relationship_type = db.Column(db.String(50), nullable=False)  # 'associated_with', 'found_in', etc.
    strength = db.Column(db.Float, default=1.0)
    discovered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        Index('idx_entity_relationship', 'entity1_id', 'entity2_id'),
    )


class Annotation(db.Model):
    """User annotations and notes on search results."""
    __tablename__ = 'annotations'
    
    id = db.Column(db.Integer, primary_key=True)
    search_id = db.Column(db.String(36), db.ForeignKey('search_records.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, nullable=True, index=True)  # Authentication removed - kept for backward compatibility
    
    result_id = db.Column(db.String(100), nullable=True, index=True)  # ID of the result being annotated
    annotation_type = db.Column(db.String(50), default='note')  # note, risk_assessment, tag, etc.
    content = db.Column(db.Text, nullable=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    entity_metadata = db.Column(JSON_TYPE, nullable=True)  # Renamed from 'metadata' (reserved in SQLAlchemy)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'search_id': self.search_id,
            'user_id': self.user_id,
            'result_id': self.result_id,
            'annotation_type': self.annotation_type,
            'content': self.content,
            'created_at': self.created_at.isoformat() + 'Z' if self.created_at else None,
            'updated_at': self.updated_at.isoformat() + 'Z' if self.updated_at else None,
        }


class ScheduledScan(db.Model):
    """Scheduled automated scans."""
    __tablename__ = 'scheduled_scans'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True, index=True)  # Authentication removed - kept for backward compatibility
    
    name = db.Column(db.String(200), nullable=False)
    query = db.Column(db.Text, nullable=False)
    mode = db.Column(db.String(20), default='both')
    
    # Schedule
    schedule_type = db.Column(db.String(20), nullable=False)  # daily, weekly, monthly, custom
    schedule_config = db.Column(JSON_TYPE, nullable=True)  # Cron expression or schedule details
    
    # Status
    is_active = db.Column(db.Boolean, default=True, index=True)
    last_run = db.Column(db.DateTime, nullable=True)
    next_run = db.Column(db.DateTime, nullable=True, index=True)
    
    # Alerts
    alert_on_findings = db.Column(db.Boolean, default=False)
    alert_keywords = db.Column(JSON_TYPE, nullable=True)  # List of keywords to alert on
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'query': self.query,
            'mode': self.mode,
            'schedule_type': self.schedule_type,
            'is_active': self.is_active,
            'last_run': self.last_run.isoformat() + 'Z' if self.last_run else None,
            'next_run': self.next_run.isoformat() + 'Z' if self.next_run else None,
        }


# Database functions for backward compatibility
def save_search(record: SearchRecord) -> None:
    """Save search record to database."""
    db.session.merge(record)
    db.session.commit()


def get_search(search_id: str, user_id: Optional[int] = None) -> Optional[SearchRecord]:
    """Get search record by ID."""
    from python_files.database import db
    q = db.session.query(SearchRecord).filter_by(id=search_id)
    if user_id:
        q = q.filter_by(user_id=user_id)
    return q.first()


def list_searches(limit: int = 50, user_id: Optional[int] = None, status: Optional[str] = None) -> List[SearchRecord]:
    """List search records."""
    from python_files.database import db
    # Use db.session.query to avoid naming conflict with SearchRecord.query column
    q = db.session.query(SearchRecord)
    if user_id:
        q = q.filter_by(user_id=user_id)
    if status:
        q = q.filter_by(status=status)
    q = q.order_by(SearchRecord.created_at.desc())
    return q.limit(limit).all()
