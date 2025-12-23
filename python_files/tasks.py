"""
tasks.py
Background tasks for DONNA AI searches
Windows-compatible threading implementation
"""
import logging
import uuid
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def search_task(query: str, mode: str, advanced: Dict[str, Any] = None, search_id: str = None) -> Dict[str, Any]:
    """
    Background search task (RQ-compatible for Redis queue)
    
    Args:
        query: Search query string
        mode: Search mode ('dark', 'surface', 'both')
        advanced: Advanced search options
        search_id: Unique search identifier
        
    Returns:
        Dict containing search results and metadata
    """
    from python_files.search_orchestrator import run_search
    from python_files.models import get_search, save_search
    from python_files.database import db
    from flask import has_app_context
    
    # Use provided search_id or generate new one
    if not search_id:
        search_id = str(uuid.uuid4())
    
    # Initialize advanced options
    if advanced is None:
        advanced = {}
    
    logger.info(f"Starting search task: {search_id} | Query: '{query}' | Mode: {mode}")
    
    # Create Flask app context if not available (needed for RQ workers)
    # RQ workers run in separate processes and need their own app context
    app_context_manager = None
    if not has_app_context():
        try:
            # Import app module and create app instance
            import app as app_module
            from python_files.config import Config
            app = app_module.create_app(Config)
            app_context_manager = app.app_context()
            app_context_manager.push()  # Push context
            logger.info(f"Created Flask app context for search task: {search_id}")
        except Exception as app_error:
            logger.error(f"Failed to create app context: {app_error}", exc_info=True)
            raise RuntimeError(f"Cannot run search task without Flask app context: {app_error}")
    
    try:
        # Use app context for all operations (if we created one, it's already pushed)
        try:
            # Get or create search record from database
            record = get_search(search_id)
            if not record:
                logger.warning(f"Search record not found: {search_id}, creating new one")
                from python_files.models import SearchRecord
                record = SearchRecord(
                    id=search_id,
                    query=query,
                    mode=mode,
                    status='running',
                    started_at=datetime.utcnow(),
                    advanced_options=advanced
                )
                db.session.add(record)
            else:
                record.status = 'running'
                record.started_at = datetime.utcnow()
            
            db.session.commit()
            logger.info(f"Search record updated: {search_id}")
            
            # Emit initial progress update
            try:
                from app import emit_search_progress
                emit_search_progress(search_id, {
                    'phase': 'tor',
                    'progress': 5,
                    'message': 'Search task started, initializing...',
                    'status': 'running'
                })
            except Exception as emit_error:
                logger.debug(f"Could not emit initial progress (non-critical): {emit_error}")
            
            # Run the actual search orchestration
            result = run_search(
                query=query,
                mode=mode,
                advanced=advanced,
                search_id=search_id
            )
            
            # Update record with results
            record.status = 'completed'
            record.completed_at = datetime.utcnow()
            record.result = result
            
            # Extract statistics from result
            if isinstance(result, dict):
                if 'statistics' in result:
                    stats = result['statistics']
                    record.total_results = stats.get('total_results', 0)
                    record.dark_web_results = stats.get('dark_web_results', 0)
                    record.surface_web_results = stats.get('surface_web_results', 0)
                
                if 'performance_metrics' in result:
                    record.performance_metrics = result['performance_metrics']
            
            save_search(record)
            
            logger.info(f"Search completed successfully: {search_id}")
            return result
            
        except Exception as e:
            error_msg = str(e)[:500]  # Limit error message length
            logger.error(f"Search task failed: {search_id} | Error: {e}", exc_info=True)
            
            # Emit failure status
            try:
                from app import emit_search_progress
                emit_search_progress(search_id, {
                    'phase': 'failed',
                    'progress': 0,
                    'message': f'Search failed: {error_msg}',
                    'status': 'failed',
                    'error': error_msg
                })
            except Exception as emit_error:
                logger.debug(f"Could not emit error status (non-critical): {emit_error}")
            
            # Update record with error
            try:
                record = get_search(search_id)
                if record:
                    record.status = 'failed'
                    record.error = error_msg
                    record.completed_at = datetime.utcnow()
                    save_search(record)
            except Exception as save_error:
                logger.error(f"Failed to save error status for {search_id}: {save_error}")
            
            # Re-raise exception with limited message
            raise RuntimeError(error_msg) from e
    finally:
        # Clean up app context if we created it
        if app_context_manager:
            try:
                app_context_manager.pop()
            except Exception as pop_error:
                logger.debug(f"Error popping app context (non-critical): {pop_error}")


def cancel_search(search_id: str) -> bool:
    """
    Cancel a running search
    
    Args:
        search_id: Unique search identifier
        
    Returns:
        True if cancelled, False otherwise
    """
    from python_files.models import get_search, save_search
    
    try:
        record = get_search(search_id)
        if not record:
            logger.warning(f"Cannot cancel search {search_id}: not found")
            return False
        
        if record.status in ['completed', 'failed', 'cancelled']:
            logger.warning(f"Cannot cancel search {search_id}: already {record.status}")
            return False
        
        record.status = 'cancelled'
        record.completed_at = datetime.utcnow()
        save_search(record)
        
        logger.info(f"Search cancelled: {search_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to cancel search {search_id}: {e}", exc_info=True)
        return False


def get_search_status(search_id: str) -> Optional[Dict[str, Any]]:
    """
    Get the current status of a search
    
    Args:
        search_id: Unique search identifier
        
    Returns:
        Dict with status info or None if not found
    """
    from python_files.models import get_search
    
    try:
        record = get_search(search_id)
        if not record:
            return None
        
        status_info = {
            'search_id': record.id,
            'query': record.query,
            'mode': record.mode,
            'status': record.status,
            'created_at': record.created_at.isoformat() + 'Z',
        }
        
        if record.completed_at:
            status_info['completed_at'] = record.completed_at.isoformat() + 'Z'
        
        if record.error:
            status_info['error'] = record.error
        
        if record.result:
            status_info['result'] = record.result
        
        return status_info
        
    except Exception as e:
        logger.error(f"Failed to get search status {search_id}: {e}", exc_info=True)
        return None


def cleanup_old_searches(days: int = 7) -> int:
    """
    Clean up old search records
    
    Args:
        days: Number of days to keep records
        
    Returns:
        Number of records deleted
    """
    from python_files.models import SearchRecord
    from python_files.database import db
    from datetime import timedelta
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Delete old records
        deleted_count = db.session.query(SearchRecord).filter(
            SearchRecord.created_at < cutoff_date
        ).delete(synchronize_session=False)
        
        db.session.commit()
        
        logger.info(f"Cleaned up {deleted_count} old search records (older than {days} days)")
        return deleted_count
        
    except Exception as e:
        logger.error(f"Failed to cleanup old searches: {e}", exc_info=True)
        db.session.rollback()
        return 0


def retry_failed_search(search_id: str) -> Optional[str]:
    """
    Retry a failed search
    
    Args:
        search_id: ID of the failed search to retry
        
    Returns:
        New search_id if successful, None otherwise
    """
    from python_files.models import get_search
    import threading
    
    try:
        original_record = get_search(search_id)
        if not original_record:
            logger.warning(f"Cannot retry search {search_id}: not found")
            return None
        
        if original_record.status != 'failed':
            logger.warning(f"Cannot retry search {search_id}: status is {original_record.status}")
            return None
        
        # Create new search with same parameters
        new_search_id = str(uuid.uuid4())
        logger.info(f"Retrying failed search {search_id} as {new_search_id}")
        
        # Run in background thread
        def run_retry():
            try:
                search_task(
                    query=original_record.query,
                    mode=original_record.mode,
                    advanced={},
                    search_id=new_search_id
                )
            except Exception as e:
                logger.error(f"Retry failed for {new_search_id}: {e}", exc_info=True)
        
        thread = threading.Thread(target=run_retry, daemon=True)
        thread.start()
        
        return new_search_id
        
    except Exception as e:
        logger.error(f"Failed to retry search {search_id}: {e}", exc_info=True)
        return None


def get_search_statistics(user_id: Optional[int] = None) -> Dict[str, Any]:
    """
    Get overall search statistics
    
    Args:
        user_id: Optional user ID to filter statistics
        
    Returns:
        Dict with statistics
    """
    from python_files.models import SearchRecord
    from python_files.database import db
    from sqlalchemy import func
    
    try:
        query = db.session.query(SearchRecord)
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        # Get counts by status
        total = query.count()
        completed = query.filter_by(status='completed').count()
        failed = query.filter_by(status='failed').count()
        running = query.filter_by(status='running').count()
        queued = query.filter_by(status='queued').count()
        
        # Get average results
        avg_results = query.filter(SearchRecord.total_results > 0).with_entities(
            func.avg(SearchRecord.total_results)
        ).scalar() or 0
        
        stats = {
            'total_searches': total,
            'completed': completed,
            'failed': failed,
            'running': running,
            'queued': queued,
            'success_rate': round((completed / total * 100) if total > 0 else 0, 2),
            'average_results': round(float(avg_results), 2) if avg_results else 0
        }
        
        logger.debug(f"Search statistics: {stats}")
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get search statistics: {e}", exc_info=True)
        return {
            'total_searches': 0,
            'completed': 0,
            'failed': 0,
            'running': 0,
            'queued': 0,
            'success_rate': 0,
            'average_results': 0
        }