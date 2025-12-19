"""
API routes for DONNA AI.
Handles search initiation, status polling, history, and exports.
"""

from flask import Blueprint, jsonify, request, session, current_app, send_file
from datetime import datetime
import uuid

# Import from your modules
from search_orchestrator import run_search
from exporter import export_pdf, export_markdown, export_json, export_csv 
from models import SearchRecord, save_search, get_search, list_searches
from app import task_queue, record_search_in_session, update_search_status_in_session


api_bp = Blueprint("api", __name__)

@api_bp.route("/search", methods=["POST"])
def search():
    queue = current_app.extensions.get("task_queue")

    if queue is None:
        return jsonify({
            "error": "Search queue unavailable. Redis is not running.",
            "status": 503
        }), 503

    data = request.get_json()
    query = data.get("query")
    mode = data.get("mode")
    advanced = data.get("advanced", {})

    # Create job - job_id will be retrieved from RQ context in the task
    job = queue.enqueue(
        "tasks.search_task",
        query=query,
        mode=mode,
        advanced=advanced,
        job_timeout=None
    )

    # Use job_id as search_id since they're the same identifier
    search_id = job.id
    
    # Record search in session for history tracking
    try:
        record_search_in_session(query, mode, search_id, "queued")
    except Exception as e:
        current_app.logger.warning(f"Failed to record search in session: {e}")

    return jsonify({
        "job_id": job.id,
        "search_id": search_id,
        "status": "queued"
    }), 202


@api_bp.route('/search/<search_id>/status', methods=['GET'])
def get_search_status(search_id):
    """Get status and results of a search."""
    try:
        # Try to get from models
        record = get_search(search_id)
        
        if not record:
            # Check if it's in session history as fallback
            from flask import session
            history = session.get('search_history', [])
            for item in history:
                if item.get('id') == search_id:
                    return jsonify({
                        'search_id': search_id,
                        'status': item.get('status', 'unknown'),
                        'query': item.get('query', ''),
                        'mode': item.get('scope', 'both'),
                        'created_at': item.get('created_at', ''),
                        'result': None
                    })
            
            return jsonify({'error': 'Search not found'}), 404
        
        response = {
            'search_id': search_id,
            'status': record.status,
            'query': record.query,
            'mode': record.mode,
            'created_at': record.created_at.isoformat() + 'Z',
        }
        
        # Include results if completed
        if record.status == 'completed':
            response['result'] = record.to_full_dict()
        
        # Include error if failed
        if record.status == 'failed' and record.error:
            response['error'] = record.error
        
        return jsonify(response)
        
    except Exception as e:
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
        else:  # json
            buf = export_json(report)
            mimetype = 'application/json'
            filename = f'donna_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        
        from flask import send_file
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
        from flask import current_app, session
        from config import get_config
        
        config = get_config()
        active_mode = session.get('provider_mode', config.AI_PROVIDER_MODE)
        
        return jsonify({
            'active_mode': active_mode,
            'available_modes': ['cloud', 'local'],
            'gemini_configured': bool(config.GEMINI_API_KEY),
            'ollama_configured': bool(config.OLLAMA_ENDPOINT)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting providers: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/providers/select', methods=['POST'])
def select_provider():
    """Change active AI provider mode."""
    try:
        from flask import current_app, session
        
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