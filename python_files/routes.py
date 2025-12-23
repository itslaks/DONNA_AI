"""
routes.py
API routes for DONNA AI.
Handles search initiation, status polling, history, and exports.
Production-grade with comprehensive error handling and validation.
"""

from flask import Blueprint, jsonify, request, session, current_app, send_file
from datetime import datetime
import uuid
import logging
from functools import wraps

# Import from your modules
from python_files.exporter import (
    export_pdf, export_markdown, export_json, export_csv,
    export_xml, export_html, export_excel, export_yaml
) 
from python_files.models import get_search, list_searches, SearchRecord
from python_files.validators import (
    validate_search_query, validate_search_mode, validate_search_id,
    validate_export_format, validate_limit, validate_ai_action,
    ValidationError
)
# Authentication removed - no login/register required

from app import record_search_in_session, update_search_status_in_session

logger = logging.getLogger(__name__)

api_bp = Blueprint("api", __name__)


def handle_errors(f):
    """Decorator for comprehensive error handling."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValidationError as e:
            logger.warning(f"Validation error in {f.__name__}: {e}")
            return jsonify({'error': str(e), 'type': 'validation_error'}), 400
        except ValueError as e:
            logger.warning(f"Value error in {f.__name__}: {e}")
            return jsonify({'error': str(e), 'type': 'value_error'}), 400
        except KeyError as e:
            logger.warning(f"Missing key in {f.__name__}: {e}")
            return jsonify({'error': f'Missing required field: {e}', 'type': 'missing_field'}), 400
        except Exception as e:
            logger.error(f"Unexpected error in {f.__name__}: {e}", exc_info=True)
            return jsonify({
                'error': 'An internal error occurred',
                'type': 'internal_error',
                'message': str(e) if current_app.config.get('DEBUG') else 'Please try again later'
            }), 500
    return decorated_function

# Authentication removed - no login/register required

# Search routes
@api_bp.route("/search", methods=["POST"])
@handle_errors
def search():
    """Initiate a new search with comprehensive validation."""
    import threading
    from python_files.tasks import search_task

    # Validate request
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.get_json()
    if not data:
        raise ValidationError("Request body cannot be empty")
    
    # Validate and sanitize inputs
    query = validate_search_query(data.get("query", ""))
    mode = validate_search_mode(data.get("mode", "both"))
    advanced = data.get("advanced", {})
    
    # Validate advanced parameters
    if not isinstance(advanced, dict):
        raise ValidationError("Advanced parameters must be a dictionary")
    
    # Limit advanced parameters
    max_workers = min(int(advanced.get("max_workers", 16)), 32)
    dark_limit = min(int(advanced.get("dark_limit", 25)), 100)
    surface_limit = min(int(advanced.get("surface_limit", 40)), 200)
    
    advanced = {
        "max_workers": max_workers,
        "dark_limit": dark_limit,
        "surface_limit": surface_limit,
        "provider_mode": session.get("provider_mode", "cloud")
    }

    logger.info(
        f"Starting search: query='{query[:50]}...', mode={mode}, provider={advanced['provider_mode']}"
    )

    search_id = str(uuid.uuid4())
    user_id = None  # No authentication required

    # Create search record in database (if available)
    try:
        from python_files.database import db
        from flask import current_app
        
        # Check if database is available
        db_available = current_app.extensions.get('database_available', True)
        if db_available and db and hasattr(SearchRecord, 'query'):
            record = SearchRecord(
                id=search_id,
                user_id=user_id,
                query=query,
                mode=mode,
                status='queued',
                advanced_options=advanced
            )
            db.session.add(record)
            db.session.commit()
            logger.info(f"Search record created in database: {search_id}")
    except Exception as e:
        logger.warning(f"Failed to create search record in database: {e}")
        # Continue without database - use session fallback
        logger.info("Using session-based storage for search record")
    
    # Also record in session for backward compatibility
    try:
        record_search_in_session(query, mode, search_id, "queued")
    except Exception as e:
        logger.warning(f"Failed to record search in session: {e}")

    # Use RQ queue instead of threading for better scalability
    try:
        task_queue = current_app.extensions.get('task_queue')
        if task_queue:
            # Check if there are active workers before enqueueing
            # If no workers, fall back to threading immediately
            try:
                from rq import Worker
                workers = list(Worker.all(connection=task_queue.connection))
                active_workers = [w for w in workers if w.state in ('busy', 'idle')]
                
                if not active_workers:
                    logger.warning("No active RQ workers detected, falling back to threading")
                    task_queue = None  # Force fallback to threading
                else:
                    logger.info(f"Found {len(active_workers)} active RQ worker(s)")
            except Exception as worker_check_error:
                logger.debug(f"Could not check for active workers: {worker_check_error}, will try to enqueue anyway")
                # Continue with enqueueing - worker might start later
            
            if task_queue:
                # Enqueue job in Redis queue
                try:
                    job = task_queue.enqueue(
                        'python_files.tasks.search_task',
                        query=query,
                        mode=mode,
                        advanced=advanced,
                        search_id=search_id,
                        job_timeout='30m',  # 30 minute timeout
                        result_ttl=86400  # Keep results for 24 hours
                    )
                    logger.info(f"Search {search_id} enqueued as job {job.id}")
                except Exception as queue_error:
                    logger.warning(f"Failed to enqueue in Redis queue: {queue_error}, falling back to threading")
                    task_queue = None  # Force fallback to threading
        
        if not task_queue:
            # Fallback to threading if Redis is not available
            logger.warning("Redis queue not available, falling back to threading")
            import threading
            from python_files.tasks import search_task
            
            app = current_app._get_current_object()
            from app import socketio as global_socketio
            app_socketio = global_socketio

            def run_search_async():
                with app.app_context():
                    try:
                        if 'socketio' not in app.extensions:
                            app.extensions['socketio'] = app_socketio
                        logger.info(f"Background thread started for search: {search_id}")
                        search_task(
                            query=query,
                            mode=mode,
                            advanced=advanced,
                            search_id=search_id,
                        )
                    except Exception as e:
                        logger.error(f"Search thread failed: {e}", exc_info=True)
                        try:
                            from python_files.models import get_search, save_search
                            record = get_search(search_id)
                            if record:
                                record.status = 'failed'
                                record.error = str(e)[:500]
                                save_search(record)
                        except Exception as save_error:
                            logger.warning(f"Failed to save search status: {save_error}")

            thread = threading.Thread(
                target=run_search_async,
                daemon=True,
                name=f"search-{search_id[:8]}"
            )
            thread.start()
            logger.info(f"Search {search_id} started in background thread")
    except Exception as e:
        logger.error(f"Failed to start search: {e}", exc_info=True)
        # Don't raise - return error response instead
        return jsonify({
            "error": "Failed to start search",
            "message": str(e)[:200],
            "search_id": search_id
        }), 500

    return jsonify({
        "job_id": search_id,
        "search_id": search_id,
        "status": "queued",
        "message": "Search queued successfully"
    }), 202


@api_bp.route('/search/<search_id>/status', methods=['GET'])
@handle_errors
def get_search_status(search_id):
    """Get current status of a search with validation."""
    # Validate search ID format
    search_id = validate_search_id(search_id)
    
    try:
        from python_files.tasks import get_search_status as get_task_status
        from python_files.models import get_search
        
        logger.debug(f"Getting search status for: {search_id}")
        
        # First try to get from tasks
        status_info = None
        try:
            status_info = get_task_status(search_id)
        except Exception as e:
            logger.debug(f"Could not get status from tasks: {e}")
        
        # If not found or incomplete, try to get from models
        if not status_info:
            record = get_search(search_id)
            if record:
                status_info = {
                    'search_id': record.id,
                    'query': record.query,
                    'mode': record.mode,
                    'status': record.status or 'queued',
                    'created_at': record.created_at.isoformat() + 'Z',
                }
                if record.completed_at:
                    status_info['completed_at'] = record.completed_at.isoformat() + 'Z'
                if record.error:
                    status_info['error'] = record.error[:500]  # Limit error length
                if record.result:
                    status_info['result'] = record.result
            else:
                logger.warning(f"Search not found: {search_id}")
                return jsonify({'error': 'Search not found', 'search_id': search_id}), 404
        else:
            # If we got status from tasks, also check models for result
            try:
                record = get_search(search_id)
                if record:
                    # Update status from record if more recent
                    if record.status:
                        status_info['status'] = record.status
                    if record.completed_at:
                        status_info['completed_at'] = record.completed_at.isoformat() + 'Z'
                    if record.error:
                        status_info['error'] = record.error[:500]
                    # Always include result if available
                    if record.result:
                        status_info['result'] = record.result
            except Exception as e:
                logger.debug(f"Could not merge model data: {e}")
        
        # Final check: if status is completed but no result, try to get it
        if status_info.get('status') == 'completed' and 'result' not in status_info:
            try:
                record = get_search(search_id)
                if record and record.result:
                    status_info['result'] = record.result
                    logger.info(f"Added result to status for completed search: {search_id}")
            except Exception as e:
                logger.debug(f"Could not fetch result: {e}")
        
        # Include performance metrics if available in result
        if status_info.get('result') and isinstance(status_info['result'], dict):
            if 'performance_metrics' in status_info['result']:
                status_info['performance_metrics'] = status_info['result'].get('performance_metrics')
        
        logger.debug(
            f"Returning status for {search_id}: "
            f"status={status_info.get('status')}, "
            f"has_result={bool(status_info.get('result'))}"
        )
        return jsonify(status_info)
        
    except Exception as e:
        logger.error(f"Error getting search status: {e}", exc_info=True)
        raise


@api_bp.route('/search/history', methods=['GET'])
@handle_errors
def get_search_history():
    """Get recent search history with validation."""
    limit = validate_limit(request.args.get('limit', 50, type=int), max_limit=100, default=50)
    user_id = None  # No authentication required
    
    try:
        records = list_searches(limit=limit, user_id=user_id)
        
        return jsonify({
            'items': [r.to_dict() for r in records],
            'total': len(records),
            'limit': limit
        })
        
    except Exception as e:
        logger.error(f"Error getting search history: {e}", exc_info=True)
        # Return empty result instead of raising to prevent 500 errors
        return jsonify({
            'items': [],
            'total': 0,
            'limit': limit,
            'error': 'Failed to load search history'
        }), 200


@api_bp.route('/export', methods=['POST'])
@handle_errors
def export_report():
    """
    Export a report in various formats with validation.
    
    Payload:
    {
        "format": "pdf" | "json" | "markdown" | "csv",
        "report": {...},
        "table": [...]
    }
    """
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.json or {}
    format_type = validate_export_format(data.get('format', 'json'))
    report = data.get('report', {})
    table = data.get('table', [])
    
    if not report:
        raise ValidationError('Report data is required')
    
    if not isinstance(report, dict):
        raise ValidationError('Report must be a dictionary')
    
    if not isinstance(table, list):
        raise ValidationError('Table must be a list')
    
    # Generate export based on format
    try:
        if format_type == 'pdf':
            buf = export_pdf(report.get('query', 'Report'), report)
            mimetype = 'application/pdf'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        elif format_type == 'markdown':
            buf = export_markdown(report)
            mimetype = 'text/markdown'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
        elif format_type == 'csv':
            # Convert report to table format if needed
            if not table:
                table = [report.get('statistics', {})]
            buf = export_csv(table)
            mimetype = 'text/csv'
            filename = f'donna_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        elif format_type == 'xml':
            buf = export_xml(report)
            mimetype = 'application/xml'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xml'
        elif format_type == 'html':
            buf = export_html(report)
            mimetype = 'text/html'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'
        elif format_type in ['excel', 'xlsx']:
            buf = export_excel(report)
            mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        elif format_type == 'yaml':
            buf = export_yaml(report)
            mimetype = 'application/x-yaml'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.yaml'
        else:  # json
            buf = export_json(report)
            mimetype = 'application/json'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        return send_file(
            buf,
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        logger.error(f"Error exporting report: {e}", exc_info=True)
        raise


@api_bp.route('/providers', methods=['GET'])
@handle_errors
def get_providers():
    """Get current AI provider configuration."""
    from python_files.config import Config
    
    active_mode = session.get('provider_mode', Config.AI_PROVIDER_MODE)
    
    return jsonify({
        'active_mode': active_mode,
        'available_modes': ['cloud', 'local'],
        'gemini_configured': bool(Config.GEMINI_API_KEY),
        'ollama_configured': bool(Config.OLLAMA_ENDPOINT),
        'ollama_endpoint': Config.OLLAMA_ENDPOINT if hasattr(Config, 'OLLAMA_ENDPOINT') else None
    })


@api_bp.route('/providers/select', methods=['POST'])
@handle_errors
def select_provider():
    """Change active AI provider mode with validation."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.json or {}
    mode = data.get('provider_mode', 'cloud')
    
    if mode not in ['cloud', 'local']:
        raise ValidationError('Invalid provider mode. Must be "cloud" or "local"')
    
    # Store in session
    session['provider_mode'] = mode
    session.modified = True
    
    logger.info(f"Provider mode changed to: {mode}")
    
    return jsonify({
        'success': True,
        'active_mode': mode,
        'message': f'Switched to {mode} mode'
    })


@api_bp.route('/performance/metrics', methods=['GET'])
@handle_errors
def get_performance_metrics():
    """Get performance metrics and statistics."""
    try:
        from python_files.performance_monitor import get_performance_monitor
        from python_files.cache_manager import get_cache_stats
        
        perf_monitor = get_performance_monitor()
        stats = perf_monitor.get_stats() if perf_monitor else {}
        recent_metrics = perf_monitor.get_recent_metrics(limit=50) if perf_monitor else []
        cache_stats = get_cache_stats()
        
        return jsonify({
            'success': True,
            'performance_stats': stats,
            'recent_metrics': recent_metrics,
            'cache_stats': cache_stats
        })
        
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}", exc_info=True)
        # Return empty metrics instead of failing
        return jsonify({
            'success': True,
            'performance_stats': {},
            'recent_metrics': [],
            'cache_stats': {},
            'error': 'Metrics temporarily unavailable'
        })


@api_bp.route('/cache/clear', methods=['POST'])
@handle_errors
def clear_cache():
    """Clear all caches."""
    try:
        from python_files.cache_manager import clear_all_caches
        clear_all_caches()
        logger.info("Cache cleared successfully")
        return jsonify({
            'success': True,
            'message': 'All caches cleared'
        })
    except Exception as e:
        logger.error(f"Error clearing cache: {e}", exc_info=True)
        raise


@api_bp.route('/collaboration/session/<search_id>', methods=['GET'])
@handle_errors
def get_collaboration_session(search_id):
    """Get collaboration session information with validation."""
    search_id = validate_search_id(search_id)
    
    from python_files.config import Config
    if not Config.ENABLE_COLLABORATION:
        return jsonify({'error': 'Collaboration is disabled'}), 403
    
    try:
        from python_files.collaboration import get_collaboration_manager
        collab = get_collaboration_manager()
        summary = collab.get_session_summary(search_id)
        return jsonify(summary)
    except Exception as e:
        logger.error(f"Error getting collaboration session: {e}", exc_info=True)
        raise


@api_bp.route('/collaboration/share', methods=['POST'])
@handle_errors
def share_search():
    """Share a search session with validation."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    from python_files.config import Config
    if not Config.ENABLE_COLLABORATION:
        return jsonify({'error': 'Collaboration is disabled'}), 403
    
    data = request.json or {}
    search_id = validate_search_id(data.get('search_id', ''))
    is_public = bool(data.get('is_public', False))
    
    try:
        from python_files.collaboration import get_collaboration_manager
        collab = get_collaboration_manager()
        session_data = collab.share_search(search_id, is_public)
        
        return jsonify({
            'success': True,
            'session': session_data,
            'share_token': session_data.get('share_token') if is_public else None
        })
    except Exception as e:
        logger.error(f"Error sharing search: {e}", exc_info=True)
        raise


@api_bp.route('/blockchain/trace', methods=['POST'])
@handle_errors
def trace_blockchain():
    """Trace cryptocurrency address."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.get_json()
    address = data.get('address', '').strip()
    currency = data.get('currency', 'bitcoin').strip().lower()
    
    if not address:
        raise ValidationError("Address is required")
    
    try:
        from python_files.blockchain_tracer import get_blockchain_tracer
        tracer = get_blockchain_tracer()
        result = tracer.trace_address(address, currency)
        
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        logger.error(f"Error tracing blockchain address: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/scheduled-scans', methods=['GET'])
@handle_errors
def list_scheduled_scans():
    """List scheduled scans."""
    user_id = None  # No authentication required
    
    try:
        from python_files.models import ScheduledScan
        from python_files.database import db
        scans = db.session.query(ScheduledScan).filter_by(user_id=user_id).order_by(ScheduledScan.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'scans': [s.to_dict() for s in scans]
        })
    except Exception as e:
        logger.error(f"Error listing scheduled scans: {e}", exc_info=True)
        raise


@api_bp.route('/scheduled-scans', methods=['POST'])
@handle_errors
def create_scheduled_scan():
    """Create a new scheduled scan."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.get_json()
    user_id = None  # No authentication required
    
    name = data.get('name', '').strip()
    query = data.get('query', '').strip()
    mode = validate_search_mode(data.get('mode', 'both'))
    schedule_type = data.get('schedule_type', 'daily')
    schedule_config = data.get('schedule_config')
    alert_on_findings = data.get('alert_on_findings', False)
    alert_keywords = data.get('alert_keywords', [])
    
    if not name or not query:
        raise ValidationError("Name and query are required")
    
    try:
        from python_files.models import ScheduledScan
        from python_files.database import db
        from python_files.scheduler import schedule_scan
        
        scan = ScheduledScan(
            user_id=user_id,
            name=name,
            query=query,
            mode=mode,
            schedule_type=schedule_type,
            schedule_config=schedule_config,
            is_active=True,
            alert_on_findings=alert_on_findings,
            alert_keywords=alert_keywords
        )
        
        db.session.add(scan)
        db.session.commit()
        
        # Schedule the scan
        schedule_scan(scan)
        
        return jsonify({
            'success': True,
            'scan': scan.to_dict()
        }), 201
    except Exception as e:
        logger.error(f"Error creating scheduled scan: {e}", exc_info=True)
        raise


@api_bp.route('/system/stats', methods=['GET'])
@handle_errors
def get_system_stats():
    """Get system statistics."""
    try:
        from python_files.features import get_system_stats
        stats = get_system_stats()
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        logger.error(f"Error getting system stats: {e}", exc_info=True)
        raise


@api_bp.route('/features/status', methods=['GET'])
@handle_errors
def get_features_status():
    """Get feature status."""
    try:
        from python_files.features import get_feature_manager
        
        feature_manager = get_feature_manager()
        features = feature_manager.get_feature_status()
        
        # Return all features (no role-based filtering)
        filtered_features = features
        
        # Authentication removed - no user_role needed
        return jsonify({
            'success': True,
            'features': filtered_features
        })
    except Exception as e:
        logger.error(f"Error getting features status: {e}", exc_info=True)
        raise


@api_bp.route('/ai-action', methods=['POST'])
@handle_errors
def ai_action():
    """Perform AI action on a source with comprehensive validation."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    from python_files.config import Config
    from python_files.ai_provider import generate_text
    
    data = request.json or {}
    source = data.get('source', {})
    query = data.get('query', '')
    
    # Validate action and source
    action, validated_source = validate_ai_action(data.get('action', 'summarize'), source)
    
    title = validated_source.get('title', '')
    snippet = validated_source.get('snippet', '')
    url = validated_source.get('url', '')
    
    # Validate query if provided
    if query:
        from python_files.validators import sanitize_string
        query = sanitize_string(query, max_length=500)
    
    # Build prompt based on action
    action_prompts = {
        'summarize': f"Summarize the following content in 2-3 sentences:\n\nTitle: {title}\nContent: {snippet}",
        'elaborate': f"Elaborate and provide more details about the following:\n\nTitle: {title}\nContent: {snippet}",
        'simplify': f"Explain the following in simple terms:\n\nTitle: {title}\nContent: {snippet}",
        'keypoints': f"Extract the key points from:\n\nTitle: {title}\nContent: {snippet}",
        'explain': f"Explain what this is about:\n\nTitle: {title}\nContent: {snippet}"
    }
    
    prompt = action_prompts.get(action, action_prompts['summarize'])
    
    # Get provider mode from session
    provider_mode = session.get('provider_mode', Config.AI_PROVIDER_MODE)
    
    try:
        # Try to use AI provider
        result_text = generate_text(prompt, provider=provider_mode)
        if not result_text or len(result_text.strip()) < 10:
            raise ValueError("AI returned empty or too short response")
    except Exception as e:
        logger.warning(f"AI action failed, using fallback: {e}")
        # Fallback to simple text processing
        if action == 'summarize':
            result_text = f"Summary: {snippet[:200]}..." if len(snippet) > 200 else snippet
        elif action == 'keypoints':
            sentences = snippet.split('.')[:3]
            result_text = "Key Points:\n" + "\n".join(f"• {s.strip()}" for s in sentences if s.strip())
        else:
            result_text = snippet[:300] + "..." if len(snippet) > 300 else snippet
    
    return jsonify({
        'success': True,
        'result': result_text,
        'action': action
    })