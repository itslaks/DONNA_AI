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
    Background search task (Windows-compatible threading)
    
    Args:
        query: Search query string
        mode: Search mode ('dark', 'surface', 'both')
        advanced: Advanced search options
        search_id: Unique search identifier
        
    Returns:
        Dict containing search results and metadata
    """
    from python_files.search_orchestrator import run_search
    from python_files.models import save_search, get_search, SearchRecord
    
    # Use provided search_id or generate new one
    if not search_id:
        search_id = str(uuid.uuid4())
    
    # Initialize advanced options
    if advanced is None:
        advanced = {}
    
    logger.info(f"Starting search task: {search_id} | Query: '{query}' | Mode: {mode}")
    
    try:
        # Create search record
        record = SearchRecord(search_id, query, mode)
        record.status = 'running'
        save_search(record)
        
        logger.info(f"Search record created: {search_id}")
        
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
        save_search(record)
        
        logger.info(f"Search completed successfully: {search_id}")
        return result
        
    except Exception as e:
        error_msg = str(e)[:500]  # Limit error message length
        logger.error(f"Search task failed: {search_id} | Error: {e}", exc_info=True)
        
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
    from python_files.models import list_searches, _searches
    from datetime import timedelta
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        deleted_count = 0
        
        records = list_searches(limit=1000)
        for record in records:
            if record.created_at < cutoff_date:
                if record.id in _searches:
                    del _searches[record.id]
                    deleted_count += 1
        
        logger.info(f"Cleaned up {deleted_count} old search records (older than {days} days)")
        return deleted_count
        
    except Exception as e:
        logger.error(f"Failed to cleanup old searches: {e}", exc_info=True)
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


def get_search_statistics() -> Dict[str, Any]:
    """
    Get overall search statistics
    
    Returns:
        Dict with statistics
    """
    from python_files.models import list_searches
    
    try:
        records = list_searches(limit=1000)
        
        total = len(records)
        completed = sum(1 for r in records if r.status == 'completed')
        failed = sum(1 for r in records if r.status == 'failed')
        running = sum(1 for r in records if r.status == 'running')
        queued = sum(1 for r in records if r.status == 'queued')
        
        stats = {
            'total_searches': total,
            'completed': completed,
            'failed': failed,
            'running': running,
            'queued': queued,
            'success_rate': round((completed / total * 100) if total > 0 else 0, 2)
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
            'success_rate': 0
        }