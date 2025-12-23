"""
features.py
Additional features and utilities for DONNA AI
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from flask import current_app

logger = logging.getLogger(__name__)


class FeatureManager:
    """Manages additional features and utilities."""
    
    def __init__(self):
        self.enabled_features = {
            'blockchain_tracing': True,
            'ml_duplicate_detection': True,
            'scheduled_scans': True,
            'entity_extraction': True,
            'threat_intelligence': True,
            'collaboration': True,
        }
    
    def get_feature_status(self) -> Dict[str, bool]:
        """Get status of all features."""
        return self.enabled_features.copy()
    
    def enable_feature(self, feature_name: str) -> bool:
        """Enable a feature."""
        if feature_name in self.enabled_features:
            self.enabled_features[feature_name] = True
            logger.info(f"Feature enabled: {feature_name}")
            return True
        return False
    
    def disable_feature(self, feature_name: str) -> bool:
        """Disable a feature."""
        if feature_name in self.enabled_features:
            self.enabled_features[feature_name] = False
            logger.info(f"Feature disabled: {feature_name}")
            return True
        return False


def get_feature_manager() -> FeatureManager:
    """Get singleton FeatureManager instance."""
    global _feature_manager
    if '_feature_manager' not in globals():
        _feature_manager = FeatureManager()
    return _feature_manager


def get_system_stats() -> Dict[str, Any]:
    """Get system statistics."""
    try:
        from python_files.models import SearchRecord, User, Entity, ScheduledScan
        from python_files.database import db
        from sqlalchemy import func
        
        stats = {
            'total_searches': db.session.query(SearchRecord).count(),
            'total_entities': db.session.query(Entity).count(),
            'active_scheduled_scans': db.session.query(ScheduledScan).filter_by(is_active=True).count(),
            'completed_searches': db.session.query(SearchRecord).filter_by(status='completed').count(),
            'failed_searches': db.session.query(SearchRecord).filter_by(status='failed').count(),
            'running_searches': db.session.query(SearchRecord).filter_by(status='running').count(),
        }
        
        # Get recent activity
        recent_date = datetime.utcnow() - timedelta(days=7)
        stats['recent_searches'] = db.session.query(SearchRecord).filter(
            SearchRecord.created_at >= recent_date
        ).count()
        
        return stats
    except Exception as e:
        logger.error(f"Error getting system stats: {e}", exc_info=True)
        return {}


def validate_feature_access(feature_name: str, user_role: str = 'user') -> bool:
    """Validate if user has access to a feature."""
    feature_manager = get_feature_manager()
    
    if not feature_manager.enabled_features.get(feature_name, False):
        return False
    
    # Role-based feature access
    role_permissions = {
        'admin': ['all'],
        'analyst': ['blockchain_tracing', 'ml_duplicate_detection', 'scheduled_scans', 'entity_extraction', 'threat_intelligence'],
        'user': ['entity_extraction', 'threat_intelligence'],
    }
    
    user_permissions = role_permissions.get(user_role, [])
    
    if 'all' in user_permissions:
        return True
    
    return feature_name in user_permissions

