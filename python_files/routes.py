"""
routes.py
API routes for DONNA AI.
Handles search initiation, status polling, history, and exports.
"""

from flask import Blueprint, jsonify, request, session, current_app, send_file
from datetime import datetime
import uuid

# Import from your modules
from python_files.exporter import (
    export_pdf, export_markdown, export_json, export_csv,
    export_xml, export_html, export_excel, export_yaml
) 
from python_files.models import get_search, list_searches

from app import record_search_in_session, update_search_status_in_session


api_bp = Blueprint("api", __name__)

@api_bp.route("/search", methods=["POST"])
def search():
    import threading
    from python_files.tasks import search_task

    data = request.get_json()
    query = data.get("query")
    mode = data.get("mode")
    advanced = data.get("advanced", {})

    provider_mode = session.get("provider_mode", "cloud")
    advanced["provider_mode"] = provider_mode

    current_app.logger.info(
        f"Starting search: query='{query}', mode={mode}, provider={provider_mode}"
    )

    search_id = str(uuid.uuid4())

    try:
        record_search_in_session(query, mode, search_id, "queued")
    except Exception as e:
        current_app.logger.warning(f"Failed to record search in session: {e}")

    # 👇 CAPTURE REAL APP OBJECT
    app = current_app._get_current_object()
    
    # Store socketio in a way that's accessible from background thread
    from app import socketio as global_socketio
    app_socketio = global_socketio

    # 👇 MUST BE NESTED HERE
    def run_search_async():
        with app.app_context():
            try:
                # Ensure socketio is available in app extensions
                if 'socketio' not in app.extensions:
                    app.extensions['socketio'] = app_socketio
                
                app.logger.info(
                    f"Background thread started for search: {search_id}"
                )
                search_task(
                    query=query,
                    mode=mode,
                    advanced=advanced,
                    search_id=search_id,
                )
            except Exception as e:
                app.logger.error(
                    f"Search thread failed: {e}", exc_info=True
                )

    # Start background thread
    thread = threading.Thread(
        target=run_search_async,
        daemon=True
    )
    thread.start()

    return jsonify({
        "job_id": search_id,
        "search_id": search_id,
        "status": "queued"
    }), 202


@api_bp.route('/search/<search_id>/status', methods=['GET'])
def get_search_status(search_id):
    """Get current status of a search."""
    try:
        from python_files.tasks import get_search_status as get_task_status
        from python_files.models import get_search
        
        current_app.logger.debug(f"Getting search status for: {search_id}")
        
        # First try to get from tasks
        status_info = get_task_status(search_id)
        
        # If not found or incomplete, try to get from models
        if not status_info:
            record = get_search(search_id)
            if record:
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
            else:
                current_app.logger.warning(f"Search not found: {search_id}")
                return jsonify({'error': 'Search not found'}), 404
        else:
            # If we got status from tasks, also check models for result
            record = get_search(search_id)
            if record:
                # Update status from record if more recent
                if record.status:
                    status_info['status'] = record.status
                if record.completed_at:
                    status_info['completed_at'] = record.completed_at.isoformat() + 'Z'
                if record.error:
                    status_info['error'] = record.error
                # Always include result if available
                if record.result:
                    status_info['result'] = record.result
        
        # Final check: if status is completed but no result, try to get it
        if status_info.get('status') == 'completed' and 'result' not in status_info:
            record = get_search(search_id)
            if record and record.result:
                status_info['result'] = record.result
                current_app.logger.info(f"Added result to status for completed search: {search_id}")
        
        # Include performance metrics if available in result
        if status_info.get('result') and isinstance(status_info['result'], dict):
            if 'performance_metrics' in status_info['result']:
                status_info['performance_metrics'] = status_info['result'].get('performance_metrics')
        
        current_app.logger.debug(
            f"Returning status for {search_id}: "
            f"status={status_info.get('status')}, "
            f"has_result={bool(status_info.get('result'))}, "
            f"result_keys={list(status_info.get('result', {}).keys()) if status_info.get('result') else []}"
        )
        return jsonify(status_info)
        
    except Exception as e:
        current_app.logger.error(f"Error getting search status: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/search/history', methods=['GET'])
def get_search_history():
    """Get recent search history."""
    try:
        limit = request.args.get('limit', 50, type=int)
        records = list_searches(limit)
        
        return jsonify({
            'items': [r.to_dict() for r in records],
            'total': len(records)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/export', methods=['POST'])
def export_report():
    """
    Export a report in various formats.
    
    Payload:
    {
        "format": "pdf" | "json" | "markdown" | "csv",
        "report": {...},
        "table": [...]
    }
    """
    try:
        data = request.json
        format_type = data.get('format', 'json').lower()
        report = data.get('report', {})
        table = data.get('table', [])
        
        if not report:
            return jsonify({'error': 'Report data required'}), 400
        
        # Generate export based on format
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
        return jsonify({'error': str(e)}), 500


@api_bp.route('/providers', methods=['GET'])
def get_providers():
    """Get current AI provider configuration."""
    try:
        from python_files.config import Config
        
        active_mode = session.get('provider_mode', Config.AI_PROVIDER_MODE)
        
        return jsonify({
            'active_mode': active_mode,
            'available_modes': ['cloud', 'local'],
            'gemini_configured': bool(Config.GEMINI_API_KEY),
            'ollama_configured': bool(Config.OLLAMA_ENDPOINT)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting providers: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/providers/select', methods=['POST'])
def select_provider():
    """Change active AI provider mode."""
    try:
        data = request.json or {}
        mode = data.get('provider_mode', 'cloud')
        
        if mode not in ['cloud', 'local']:
            return jsonify({'error': 'Invalid provider mode. Must be "cloud" or "local"'}), 400
        
        # Store in session
        session['provider_mode'] = mode
        session.modified = True
        
        current_app.logger.info(f"Provider mode changed to: {mode}")
        
        return jsonify({
            'success': True,
            'active_mode': mode,
            'message': f'Switched to {mode} mode'
        })
        
    except Exception as e:
        current_app.logger.error(f"Error selecting provider: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/performance/metrics', methods=['GET'])
def get_performance_metrics():
    """Get performance metrics and statistics."""
    try:
        from python_files.performance_monitor import get_performance_monitor
        from python_files.cache_manager import get_cache_stats
        
        perf_monitor = get_performance_monitor()
        stats = perf_monitor.get_stats()
        recent_metrics = perf_monitor.get_recent_metrics(limit=50)
        cache_stats = get_cache_stats()
        
        return jsonify({
            'success': True,
            'performance_stats': stats,
            'recent_metrics': recent_metrics,
            'cache_stats': cache_stats
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting performance metrics: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/cache/clear', methods=['POST'])
def clear_cache():
    """Clear all caches."""
    try:
        from python_files.cache_manager import clear_all_caches
        clear_all_caches()
        return jsonify({
            'success': True,
            'message': 'All caches cleared'
        })
    except Exception as e:
        current_app.logger.error(f"Error clearing cache: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/collaboration/session/<search_id>', methods=['GET'])
def get_collaboration_session(search_id):
    """Get collaboration session information."""
    try:
        from python_files.config import Config
        if not Config.ENABLE_COLLABORATION:
            return jsonify({'error': 'Collaboration is disabled'}), 403
        
        from python_files.collaboration import get_collaboration_manager
        collab = get_collaboration_manager()
        summary = collab.get_session_summary(search_id)
        return jsonify(summary)
    except Exception as e:
        current_app.logger.error(f"Error getting collaboration session: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@api_bp.route('/collaboration/share', methods=['POST'])
def share_search():
    """Share a search session."""
    try:
        from python_files.config import Config
        if not Config.ENABLE_COLLABORATION:
            return jsonify({'error': 'Collaboration is disabled'}), 403
        
        data = request.json or {}
        search_id = data.get('search_id')
        is_public = data.get('is_public', False)
        
        if not search_id:
            return jsonify({'error': 'search_id is required'}), 400
        
        from python_files.collaboration import get_collaboration_manager
        collab = get_collaboration_manager()
        session_data = collab.share_search(search_id, is_public)
        
        return jsonify({
            'success': True,
            'session': session_data,
            'share_token': session_data.get('share_token') if is_public else None
        })
    except Exception as e:
        current_app.logger.error(f"Error sharing search: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500