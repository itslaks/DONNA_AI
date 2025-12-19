"""
API routes for DONNA AI.
Handles search initiation, status polling, history, and exports.
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
import uuid

# Import from your modules
from search_orchestrator import run_search
from export_helpers import export_pdf, export_markdown, export_json, export_csv
from models import SearchRecord, save_search, get_search, list_searches
from app import task_queue, record_search_in_session, update_search_status_in_session

api_bp = Blueprint('api', __name__)


@api_bp.route('/search', methods=['POST'])
def start_search():
    """
    Initiate a new intelligence search.
    
    Payload:
    {
        "query": "search terms",
        "mode": "both" | "dark" | "surface",
        "advanced": {
            "depth_profile": "quick" | "standard" | "deep",
            "provider_mode": "cloud" | "local"
        }
    }
    """
    try:
        data = request.json
        query = data.get('query', '').strip()
        mode = data.get('mode', 'both')
        advanced = data.get('advanced', {})
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Generate search ID
        search_id = str(uuid.uuid4())
        
        # Create search record
        record = SearchRecord(search_id, query, mode)
        save_search(record)
        
        # Save to session
        record_search_in_session(query, mode, search_id, status='queued')
        
        # Enqueue background job
        job = task_queue.enqueue(
            run_search,
            search_id=search_id,
            query=query,
            mode=mode,
            advanced=advanced,
            job_timeout=3600  # 1 hour timeout
        )
        
        return jsonify({
            'success': True,
            'search_id': search_id,
            'job_id': job.id,
            'status': 'queued',
            'message': 'Search queued successfully'
        }), 202
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/search/<search_id>/status', methods=['GET'])
def get_search_status(search_id):
    """Get status and results of a search."""
    try:
        record = get_search(search_id)
        
        if not record:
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
        import ai_provider
        
        return jsonify({
            'active_mode': ai_provider.get_active_provider_mode(),
            'default_model': ai_provider.get_default_model(),
            'gemini_available': ai_provider.GEMINI_AVAILABLE,
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/providers/select', methods=['POST'])
def select_provider():
    """Change active AI provider mode."""
    try:
        data = request.json
        mode = data.get('provider_mode', 'cloud')
        
        import ai_provider
        ai_provider.set_active_provider(mode)
        
        return jsonify({
            'success': True,
            'active_mode': ai_provider.get_active_provider_mode(),
            'message': f'Switched to {mode} mode'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500