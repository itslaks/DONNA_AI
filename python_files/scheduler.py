"""
scheduler.py
Scheduled automated scanning for continuous monitoring.
Uses APScheduler for task scheduling.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
import atexit

from python_files.models import ScheduledScan, SearchRecord
from python_files.database import db
from python_files.tasks import search_task

logger = logging.getLogger(__name__)

_scheduler = None


def get_scheduler() -> BackgroundScheduler:
    """Get singleton scheduler instance."""
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler()
        _scheduler.start()
        atexit.register(lambda: _scheduler.shutdown())
        logger.info("Scheduler initialized")
    return _scheduler


def schedule_scan(scan: ScheduledScan) -> bool:
    """
    Schedule an automated scan.
    
    Args:
        scan: ScheduledScan model instance
        
    Returns:
        True if scheduled successfully
    """
    try:
        scheduler = get_scheduler()
        
        # Remove existing job if any
        job_id = f"scan_{scan.id}"
        try:
            scheduler.remove_job(job_id)
        except Exception as job_error:
            logger.debug(f"Job removal failed (non-critical): {job_error}")
        
        if not scan.is_active:
            logger.info(f"Scan {scan.id} is not active, skipping schedule")
            return False
        
        # Create trigger based on schedule type
        trigger = None
        if scan.schedule_type == "daily":
            trigger = CronTrigger(hour=0, minute=0)  # Daily at midnight
        elif scan.schedule_type == "weekly":
            trigger = CronTrigger(day_of_week=0, hour=0, minute=0)  # Weekly on Sunday
        elif scan.schedule_type == "monthly":
            trigger = CronTrigger(day=1, hour=0, minute=0)  # Monthly on 1st
        elif scan.schedule_type == "custom":
            # Parse custom schedule from schedule_config
            config = scan.schedule_config or {}
            if "cron" in config:
                # Parse cron expression
                cron_parts = config["cron"].split()
                if len(cron_parts) == 5:
                    trigger = CronTrigger(
                        minute=cron_parts[0],
                        hour=cron_parts[1],
                        day=cron_parts[2],
                        month=cron_parts[3],
                        day_of_week=cron_parts[4]
                    )
            elif "interval" in config:
                # Interval-based (e.g., every 6 hours)
                interval = config["interval"]
                trigger = IntervalTrigger(hours=interval)
        else:
            # Default: daily
            trigger = CronTrigger(hour=0, minute=0)
        
        if not trigger:
            logger.error(f"Could not create trigger for scan {scan.id}")
            return False
        
        # Schedule the job
        scheduler.add_job(
            func=run_scheduled_scan,
            trigger=trigger,
            id=job_id,
            args=[scan.id],
            replace_existing=True,
            max_instances=1
        )
        
        # Update next_run
        next_run = scheduler.get_job(job_id).next_run_time
        scan.next_run = next_run
        db.session.commit()
        
        logger.info(f"Scheduled scan {scan.id} ({scan.name}) - next run: {next_run}")
        return True
        
    except Exception as e:
        logger.error(f"Error scheduling scan {scan.id}: {e}", exc_info=True)
        return False


def run_scheduled_scan(scan_id: int):
    """
    Execute a scheduled scan.
    
    Args:
        scan_id: ScheduledScan ID
    """
    try:
        from flask import has_app_context
        from python_files.database import db
        
        # Check if we have app context (should be set by scheduler)
        if not has_app_context():
            logger.warning(f"No app context for scheduled scan {scan_id} - attempting to create one")
            # Try to get app from global registry or create minimal context
            try:
                from flask import current_app
                app = current_app._get_current_object()
            except RuntimeError:
                # No app context - log error and skip
                logger.error(f"Cannot run scheduled scan {scan_id}: no Flask application context")
                return
        
        # Database operations should work if we have app context
        scan = db.session.query(ScheduledScan).get(scan_id)
        if not scan or not scan.is_active:
            logger.warning(f"Scan {scan_id} not found or not active")
            return
        
        logger.info(f"Running scheduled scan: {scan.name} (ID: {scan_id})")
        
        # Create search record
        import uuid
        search_id = str(uuid.uuid4())
        
        record = SearchRecord(
            id=search_id,
            user_id=scan.user_id,
            query=scan.query,
            mode=scan.mode,
            status='queued',
            advanced_options={"scheduled_scan_id": scan_id}
        )
        db.session.add(record)
        db.session.commit()
        
        # Run search task (this will create its own app context if needed)
        try:
            search_task(
                query=scan.query,
                mode=scan.mode,
                advanced={"scheduled_scan_id": scan_id},
                search_id=search_id
            )
            
            # Update scan
            scan.last_run = datetime.utcnow()
            db.session.commit()
            
            # Check for alerts
            if scan.alert_on_findings:
                check_and_alert(scan, search_id)
                
        except Exception as e:
            logger.error(f"Error running scheduled scan {scan_id}: {e}", exc_info=True)
            try:
                scan.last_run = datetime.utcnow()
                db.session.commit()
            except Exception as commit_error:
                logger.error(f"Error updating scan last_run: {commit_error}")
            
    except Exception as e:
        logger.error(f"Error in run_scheduled_scan: {e}", exc_info=True)


def check_and_alert(scan: ScheduledScan, search_id: str):
    """Check search results for alert keywords and send alerts."""
    try:
        from python_files.database import db
        record = db.session.query(SearchRecord).filter_by(id=search_id).first()
        if not record or not record.result:
            return
        
        alert_keywords = scan.alert_keywords or []
        if not alert_keywords:
            return
        
        # Check results for keywords
        results = record.result.get('sources', [])
        matches = []
        
        for result in results:
            content = f"{result.get('title', '')} {result.get('snippet', '')}".lower()
            for keyword in alert_keywords:
                if keyword.lower() in content:
                    matches.append({
                        'keyword': keyword,
                        'result': result.get('title', 'Unknown'),
                        'url': result.get('url', '')
                    })
        
        if matches:
            # Send alert (implement notification system)
            logger.warning(f"Alert triggered for scan {scan.id}: {len(matches)} keyword matches")
            # TODO: Implement email/Slack/webhook notifications
            
    except Exception as e:
        logger.error(f"Error checking alerts: {e}", exc_info=True)


def load_all_scheduled_scans(app=None):
    """
    Load and schedule all active scans from database.
    
    Args:
        app: Flask app instance (optional, will use current_app if available)
    """
    try:
        from flask import current_app, has_app_context
        
        # Use provided app or try to get current app context
        if app:
            with app.app_context():
                from python_files.database import db
                scans = db.session.query(ScheduledScan).filter_by(is_active=True).all()
                for scan in scans:
                    schedule_scan(scan)
                logger.info(f"Loaded {len(scans)} scheduled scans")
        elif has_app_context():
            from python_files.database import db
            scans = db.session.query(ScheduledScan).filter_by(is_active=True).all()
            for scan in scans:
                schedule_scan(scan)
            logger.info(f"Loaded {len(scans)} scheduled scans")
        else:
            logger.warning("No application context available - skipping scheduled scans load")
    except Exception as e:
        logger.error(f"Error loading scheduled scans: {e}", exc_info=True)

