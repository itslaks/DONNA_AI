"""
RQ task definitions for DONNA AI.
These functions are executed by RQ workers in background processes.
"""

import sys
import os

# Add the project root to the path so imports work in worker processes
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from search_orchestrator import run_search
from models import SearchRecord, save_search
from datetime import datetime, UTC


def search_task(query: str, mode: str = "both", advanced: dict = None, job_id: str = None):
    """
    RQ task wrapper for running searches.
    
    This function is called by RQ workers. It:
    1. Uses job_id as search_id
    2. Calls run_search from search_orchestrator
    3. Saves the result to the database
    4. Handles errors and updates status
    
    Args:
        query: Search query string
        mode: Search mode ('both', 'dark', 'surface')
        advanced: Advanced search options dict
        job_id: RQ job ID (used as search_id)
    """
    if job_id is None:
        # Try to get job_id from RQ context if available
        try:
            from rq import get_current_job
            job = get_current_job()
            if job:
                job_id = job.id
        except Exception:
            pass
    
    if not job_id:
        raise ValueError("job_id is required for search_task")
    
    search_id = job_id
    advanced = advanced or {}
    
    try:
        # Run the search
        result = run_search(
            search_id=search_id,
            query=query,
            mode=mode,
            advanced=advanced
        )
        
        # Save to database
        record = SearchRecord(
            search_id=search_id,
            query=query,
            mode=mode
        )
        record.status = 'completed'
        record.result = result
        if 'started_at' in result:
            try:
                # Parse the ISO format datetime
                started_str = result['started_at'].replace('Z', '+00:00')
                record.created_at = datetime.fromisoformat(started_str)
            except Exception:
                pass  # Keep default created_at if parsing fails
        
        save_search(record)
        
        return result
        
    except Exception as e:
        # Save error state
        try:
            record = SearchRecord(
                search_id=search_id,
                query=query,
                mode=mode
            )
            record.status = 'failed'
            record.error = str(e)
            save_search(record)
        except Exception:
            pass  # If saving fails, at least log the error
        
        # Re-raise so RQ knows the job failed
        raise

