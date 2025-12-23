"""
app.py
DONNA AI – Intelligence OSINT Platform
Core application entrypoint.

Responsibilities:
- Flask application factory
- WebSocket (Socket.IO) setup for realtime search updates
- Background task queue (RQ + Redis) for long-running searches
- Session management and search history scaffolding
- Blueprint registration for API + UI
"""

import json
import logging
import os
import platform
import threading
import subprocess
import sys
from datetime import datetime, UTC
from typing import Any, Dict, List, Optional

from flask import (
    Flask,
    g,
    jsonify,
    render_template,
    request,
    session,
)

from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from redis import Redis
from rq import Queue

import urllib3

# Suppress noisy HTTPS warnings for Tor circuit checks (development only)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

try:
    from python_files.config import Config
except ImportError:
    # Minimal fallback config so app can still run in dev while config.py is created
    class Config:  # type: ignore
        SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
        DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
        TESTING = False
        REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
        RQ_QUEUE_NAME = os.environ.get("RQ_QUEUE_NAME", "donna_searches")
        SOCKETIO_MESSAGE_QUEUE = os.environ.get("SOCKETIO_MESSAGE_QUEUE")
        SESSION_COOKIE_SECURE = False
        SESSION_COOKIE_HTTPONLY = True
        SESSION_COOKIE_SAMESITE = "Lax"


# Initialize Socket.IO with CORS
socketio = SocketIO()

redis_conn: Optional[Redis] = None
task_queue: Optional[Queue] = None

def create_app(config_class: type = Config) -> Flask:
    """
    Application factory for DONNA AI.
    """
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
    )
    app.config.from_object(config_class)

    _configure_logging(app)
    _configure_database(app)
    _configure_redis_and_queue(app)
    _configure_socketio(app)
    _register_blueprints(app)
    _register_request_hooks(app)
    _register_error_handlers(app)
    _register_cli(app)

    return app


def _configure_logging(app: Flask) -> None:
    log_level = logging.DEBUG if app.config.get("DEBUG") else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s :: %(message)s",
    )
    app.logger.setLevel(log_level)
    app.logger.info("DONNA AI starting up with log level %s", logging.getLevelName(log_level))


def _configure_database(app: Flask) -> None:
    """Configure database connection."""
    try:
        from python_files.database import init_db
        init_db(app)
        app.logger.info("✅ Database initialized successfully")
        app.extensions['database_available'] = True
    except Exception as e:
        app.logger.error(f"❌ Database initialization failed: {e}", exc_info=True)
        # Check if it's a SQLAlchemy version compatibility issue
        if "SQLCoreOperations" in str(e) or "TypingOnly" in str(e):
            app.logger.error("⚠️ SQLAlchemy version incompatibility detected!")
            app.logger.error("⚠️ Please upgrade SQLAlchemy: pip install --upgrade 'sqlalchemy>=2.0.36'")
            app.logger.error("⚠️ Or use Python 3.11 or 3.12 instead of 3.13")
        # Don't crash the app - allow it to run without database (session-based fallback)
        app.logger.warning("⚠️ Running without database - using session-based storage only")
        app.extensions['database_available'] = False


# Authentication removed - no login/register required


def _configure_redis_and_queue(app: Flask) -> None:
    global redis_conn, task_queue

    redis_url = app.config.get("REDIS_URL")
    queue_name = app.config.get("RQ_QUEUE_NAME", "donna_searches")

    try:
        redis_conn = Redis.from_url(redis_url, socket_connect_timeout=5)
        redis_conn.ping()
        task_queue = Queue(name=queue_name, connection=redis_conn)

        app.extensions["redis"] = redis_conn
        app.extensions["task_queue"] = task_queue
        app.redis_client = redis_conn

        app.logger.info("✅ Connected to Redis at %s, using RQ queue '%s'", redis_url, queue_name)
    except Exception as e:
        app.logger.error(f"❌ Redis connection failed: {e}")
        redis_conn = None
        task_queue = None
        app.extensions["redis"] = None
        app.extensions["task_queue"] = None
        app.redis_client = None
        app.logger.warning("⚠️ Running without Redis - background tasks disabled")


def _configure_socketio(app: Flask) -> None:
    message_queue = app.config.get("SOCKETIO_MESSAGE_QUEUE")
    # Allow localhost origins for development
    cors_origins = ["http://localhost:5000", "http://127.0.0.1:5000", "http://0.0.0.0:5000"]
    
    socketio.init_app(
        app,
        message_queue=message_queue,
        cors_allowed_origins=cors_origins,
        async_mode="threading",
        logger=True,
        engineio_logger=True,
        ping_timeout=60,
        ping_interval=25,
        allow_upgrades=True,
        transports=['polling', 'websocket'],
    )
    
    # Store socketio in app extensions for access from background threads
    app.extensions["socketio"] = socketio

    if message_queue:
        app.logger.info("✅ Socket.IO initialized with message queue %s", message_queue)
    else:
        app.logger.info("✅ Socket.IO initialized without external message queue")


def _register_blueprints(app: Flask) -> None:
    """Register Flask blueprints."""
    # Ensure all models are imported before routes to resolve relationships
    with app.app_context():
        try:
            # Import models to ensure all relationships are defined
            from python_files.models import SearchRecord, Entity, Annotation, ScheduledScan
            # Force relationship resolution
            _ = SearchRecord.__table__  # Access table to ensure model is registered
            app.logger.debug("All models imported and relationships resolved")
        except Exception as model_error:
            app.logger.warning(f"Model import warning (may be OK): {model_error}")
    
    try:
        from python_files.routes import api_bp
        if api_bp is not None:
            app.register_blueprint(api_bp, url_prefix="/api")
            app.logger.info("✅ API routes registered")
        else:
            app.logger.warning("API blueprint is None - API routes unavailable")
    except ImportError as import_error:
        app.logger.warning(f"routes.api_bp not found: {import_error}; API routes will be unavailable")
    except Exception as route_error:
        app.logger.error(f"Error registering API routes: {route_error}", exc_info=True)
        # Don't crash - app can still serve static files

    @app.route("/")
    def index() -> str:
        return render_template("index.html")

    @app.route("/js/<path:filename>")
    def serve_js(filename):
        from flask import send_from_directory
        return send_from_directory("static/js", filename)

    @app.route("/css/<path:filename>")
    def serve_css(filename):
        from flask import send_from_directory
        return send_from_directory("static/css", filename)

    @app.route("/images/<path:filename>")
    def serve_images(filename):
        from flask import send_from_directory
        return send_from_directory("static/images", filename)


def _register_request_hooks(app: Flask) -> None:
    @app.before_request
    def ensure_session_and_context() -> None:
        session.permanent = True

        if "search_history" not in session:
            session["search_history"] = []

        g.request_start = datetime.now(UTC)
        g.request_id = _build_request_id()
        g.client_ip = request.headers.get("X-Forwarded-For", request.remote_addr)

        app.logger.debug(
            "Incoming %s %s [request_id=%s ip=%s]",
            request.method,
            request.path,
            g.request_id,
            g.client_ip,
        )

    @app.after_request
    def add_security_and_timing_headers(response):
        """Add comprehensive security headers and timing information."""
        # Content Security Policy
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.socket.io https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self' ws: wss: http: https:; "
            "font-src 'self' data: https://fonts.gstatic.com https://cdnjs.cloudflare.com; "
            "frame-ancestors 'none';"
        )
        response.headers.setdefault("Content-Security-Policy", csp)
        
        # Security headers
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("X-XSS-Protection", "1; mode=block")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        
        # Add HSTS in production
        if not app.config.get("DEBUG") and request.is_secure:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        
        # Add request ID to response headers for debugging
        request_id = getattr(g, "request_id", None)
        if request_id:
            response.headers.setdefault("X-Request-ID", request_id)

        # Log request timing
        start: Optional[datetime] = getattr(g, "request_start", None)
        if start is not None:
            duration_ms = (datetime.now(UTC) - start).total_seconds() * 1000
            response.headers.setdefault("X-Response-Time", f"{duration_ms:.2f}ms")
            
            # Log slow requests
            if duration_ms > 1000:
                app.logger.warning(
                    "Slow request: %s %s took %.2fms [request_id=%s]",
                    request.method,
                    request.path,
                    duration_ms,
                    request_id or "-",
                )
            else:
                app.logger.debug(
                    "Completed %s %s in %.2fms [request_id=%s]",
                    request.method,
                    request.path,
                    duration_ms,
                    request_id or "-",
                )
        return response


def _register_error_handlers(app: Flask) -> None:
    """Register comprehensive error handlers."""
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle bad request errors."""
        app.logger.warning(f"Bad request: {request.path} - {error}")
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Bad request",
                "status": 400,
                "message": str(error) if app.config.get('DEBUG') else "Invalid request"
            }), 400
        return render_template("errors/400.html"), 400
    
    @app.errorhandler(403)
    def forbidden(error):
        """Handle forbidden errors."""
        app.logger.warning(f"Forbidden: {request.path}")
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Forbidden",
                "status": 403,
                "message": "You don't have permission to access this resource"
            }), 403
        return render_template("errors/403.html"), 403
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle not found errors."""
        app.logger.debug(f"Not found: {request.path}")
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Not found",
                "status": 404,
                "path": request.path
            }), 404
        return render_template("errors/404.html"), 404
    
    @app.errorhandler(429)
    def rate_limit(error):
        """Handle rate limit errors."""
        app.logger.warning(f"Rate limit exceeded: {request.path}")
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Rate limit exceeded",
                "status": 429,
                "message": "Too many requests. Please try again later."
            }), 429
        return render_template("errors/429.html"), 429
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle internal server errors."""
        app.logger.exception("Unhandled server error")
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Internal server error",
                "status": 500,
                "message": "An unexpected error occurred. Please try again later.",
                "request_id": getattr(g, "request_id", "unknown")
            }), 500
        return render_template("errors/500.html"), 500
    
    @app.errorhandler(503)
    def service_unavailable(error):
        """Handle service unavailable errors."""
        app.logger.warning(f"Service unavailable: {request.path}")
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Service unavailable",
                "status": 503,
                "message": "Service temporarily unavailable. Please try again later."
            }), 503
        return render_template("errors/503.html"), 503


def _register_cli(app: Flask) -> None:
    @app.cli.command("list-search-history")
    def list_search_history() -> None:
        app.logger.info("Search history is session-based; persistent models will be in models.py")


def record_search_in_session(query: str, scope: str, search_id: str, status: str = "queued") -> None:
    history: List[Dict[str, Any]] = session.get("search_history", [])
    history_entry = {
        "id": search_id,
        "query": query,
        "scope": scope,
        "status": status,
        "created_at": datetime.now(UTC).isoformat() + "Z",
    }
    history.insert(0, history_entry)
    session["search_history"] = history[:50]


def update_search_status_in_session(search_id: str, status: str) -> None:
    history: List[Dict[str, Any]] = session.get("search_history", [])
    for item in history:
        if item.get("id") == search_id:
            item["status"] = status
            session["search_history"] = history
            break


def _build_request_id() -> str:
    return f"req-{int(datetime.now(UTC).timestamp() * 1000)}"


@socketio.on("connect")
def handle_connect():
    emit("connection_ack", {"message": "Connected to DONNA AI realtime channel"})


@socketio.on("disconnect")
def handle_disconnect():
    pass


@socketio.on("join_search_room")
def handle_join_search_room(data):
    search_id = (data or {}).get("search_id")
    if not search_id:
        emit("error", {"message": "search_id is required to join a search room"})
        return

    room = _search_room_name(search_id)
    join_room(room)
    emit("joined_search_room", {"room": room, "search_id": search_id})


@socketio.on("leave_search_room")
def handle_leave_search_room(data):
    search_id = (data or {}).get("search_id")
    if not search_id:
        return

    room = _search_room_name(search_id)
    leave_room(room)
    emit("left_search_room", {"room": room, "search_id": search_id})
    
    # Update collaboration presence
    if Config.ENABLE_COLLABORATION:
        try:
            from python_files.collaboration import get_collaboration_manager
            user_id = session.get("user_id", request.sid)
            collab = get_collaboration_manager()
            collab.leave_session(search_id, user_id)
        except:
            pass


# Collaboration event handlers
@socketio.on("create_shared_session")
def handle_create_shared_session(data):
    """Create a shared search session for collaboration."""
    if not Config.ENABLE_COLLABORATION:
        emit("error", {"message": "Collaboration is disabled"})
        return
    
    try:
        from python_files.collaboration import get_collaboration_manager
        search_id = (data or {}).get("search_id")
        query = (data or {}).get("query", "")
        user_id = session.get("user_id", request.sid)
        
        if not search_id:
            emit("error", {"message": "search_id is required"})
            return
        
        collab = get_collaboration_manager()
        session_data = collab.create_shared_session(search_id, user_id, query)
        
        # Join the room
        room = _search_room_name(search_id)
        join_room(room)
        
        emit("shared_session_created", session_data)
        socketio.emit("user_joined_session", {
            "search_id": search_id,
            "user_id": user_id
        }, room=room)
    except Exception as e:
        emit("error", {"message": str(e)})


@socketio.on("join_shared_session")
def handle_join_shared_session(data):
    """Join a shared search session."""
    if not Config.ENABLE_COLLABORATION:
        emit("error", {"message": "Collaboration is disabled"})
        return
    
    try:
        from python_files.collaboration import get_collaboration_manager
        search_id = (data or {}).get("search_id")
        user_id = session.get("user_id", request.sid)
        
        if not search_id:
            emit("error", {"message": "search_id is required"})
            return
        
        collab = get_collaboration_manager()
        session_data = collab.join_session(search_id, user_id)
        
        if not session_data:
            emit("error", {"message": "Session not found"})
            return
        
        # Join the room
        room = _search_room_name(search_id)
        join_room(room)
        
        # Update presence
        collab.update_presence(search_id, user_id)
        
        emit("joined_shared_session", session_data)
        socketio.emit("user_joined_session", {
            "search_id": search_id,
            "user_id": user_id
        }, room=room)
    except Exception as e:
        emit("error", {"message": str(e)})


@socketio.on("add_comment")
def handle_add_comment(data):
    """Add a comment to a search result."""
    if not Config.ENABLE_COLLABORATION:
        emit("error", {"message": "Collaboration is disabled"})
        return
    
    try:
        from python_files.collaboration import get_collaboration_manager
        search_id = (data or {}).get("search_id")
        result_id = (data or {}).get("result_id")
        comment = (data or {}).get("comment")
        user_id = session.get("user_id", request.sid)
        
        if not all([search_id, result_id, comment]):
            emit("error", {"message": "search_id, result_id, and comment are required"})
            return
        
        collab = get_collaboration_manager()
        comment_data = collab.add_comment(search_id, user_id, result_id, comment)
        
        # Broadcast to all users in the session
        room = _search_room_name(search_id)
        socketio.emit("comment_added", comment_data, room=room)
    except Exception as e:
        emit("error", {"message": str(e)})


@socketio.on("get_comments")
def handle_get_comments(data):
    """Get comments for a search or result."""
    if not Config.ENABLE_COLLABORATION:
        emit("error", {"message": "Collaboration is disabled"})
        return
    
    try:
        from python_files.collaboration import get_collaboration_manager
        search_id = (data or {}).get("search_id")
        result_id = (data or {}).get("result_id")
        
        if not search_id:
            emit("error", {"message": "search_id is required"})
            return
        
        collab = get_collaboration_manager()
        comments = collab.get_comments(search_id, result_id)
        
        emit("comments", {"search_id": search_id, "result_id": result_id, "comments": comments})
    except Exception as e:
        emit("error", {"message": str(e)})


@socketio.on("add_annotation")
def handle_add_annotation(data):
    """Add an annotation to a search result."""
    if not Config.ENABLE_COLLABORATION:
        emit("error", {"message": "Collaboration is disabled"})
        return
    
    try:
        from python_files.collaboration import get_collaboration_manager
        search_id = (data or {}).get("search_id")
        result_id = (data or {}).get("result_id")
        annotation_type = (data or {}).get("type", "note")
        annotation_data = (data or {}).get("data", {})
        user_id = session.get("user_id", request.sid)
        
        if not all([search_id, result_id]):
            emit("error", {"message": "search_id and result_id are required"})
            return
        
        collab = get_collaboration_manager()
        annotation = collab.add_annotation(search_id, user_id, result_id, annotation_type, annotation_data)
        
        # Broadcast to all users in the session
        room = _search_room_name(search_id)
        socketio.emit("annotation_added", annotation, room=room)
    except Exception as e:
        emit("error", {"message": str(e)})


@socketio.on("update_presence")
def handle_update_presence(data):
    """Update user presence in a session."""
    if not Config.ENABLE_COLLABORATION:
        return
    
    try:
        from python_files.collaboration import get_collaboration_manager
        search_id = (data or {}).get("search_id")
        user_id = session.get("user_id", request.sid)
        
        if not search_id:
            return
        
        collab = get_collaboration_manager()
        collab.update_presence(search_id, user_id)
        
        # Broadcast presence update
        room = _search_room_name(search_id)
        active_users = collab.get_presence(search_id)
        socketio.emit("presence_updated", {
            "search_id": search_id,
            "active_users": active_users
        }, room=room)
    except:
        pass


def emit_search_progress(search_id: str, payload: Dict[str, Any], event: str = "search_progress") -> None:
    """
    Emit search progress updates via Socket.IO.
    Works from background threads and RQ workers by using Flask application context or Redis pub/sub.
    """
    room = _search_room_name(search_id)
    progress = payload.get('progress', 0)
    message = payload.get('message', '')
    
    # Get socketio instance - try multiple methods
    sock = None
    
    try:
        # Method 1: Try to get from Flask app context (for background threads)
        from flask import has_app_context, current_app
        
        if has_app_context():
            try:
                app = current_app._get_current_object()
                if hasattr(app, 'extensions') and 'socketio' in app.extensions:
                    sock = app.extensions['socketio']
            except Exception as e:
                logger.debug(f"SocketIO context error (non-critical): {e}")
    except:
        pass
    
    # Method 2: Use global socketio (should work with threading mode)
    if not sock and socketio:
        sock = socketio
    
    # Method 3: For RQ workers (separate processes), use Redis pub/sub
    if not sock:
        try:
            # Try to get Redis connection and publish progress update
            from python_files.config import Config
            try:
                redis_pub = Redis.from_url(Config.REDIS_URL, socket_connect_timeout=2)
                # Publish to Redis channel that the main app will subscribe to
                channel = f"donna:search_progress:{search_id}"
                redis_pub.publish(channel, json.dumps({
                    'event': event,
                    'room': room,
                    'payload': payload
                }))
                logger.debug(f"[REDIS PUB] ✅ [{search_id[:8]}] Progress {progress}%: {message}")
                return  # Successfully published to Redis
            except Exception as redis_error:
                logger.debug(f"Redis pub/sub failed (non-critical): {redis_error}")
        except Exception as redis_import_error:
            logger.debug(f"Could not use Redis pub/sub: {redis_import_error}")
    
    # Emit the event via Socket.IO if available
    logger = logging.getLogger(__name__)
    if sock:
        try:
            sock.emit(event, payload, room=room, namespace='/')
            logger.debug(f"[SOCKETIO] ✅ [{search_id[:8]}] Progress {progress}%: {message}")
        except Exception as e:
            logger.error(f"[SOCKETIO ERROR] Failed to emit: {e}", exc_info=True)
    else:
        logger.warning(f"[SOCKETIO WARNING] SocketIO not available - progress update lost: {message}")


def _search_room_name(search_id: str) -> str:
    return f"search::{search_id}"


def register_diagnostics_routes(app: Flask) -> None:
    """Register health check and diagnostic routes."""
    
    @app.route("/diag/health")
    def health() -> Any:
        """Health check endpoint for monitoring."""
        health_status = {
            "status": "ok",
            "timestamp": datetime.now(UTC).isoformat() + "Z",
            "version": "1.0.0",
            "services": {}
        }
        
        # Check Redis
        try:
            redis_ok = bool(redis_conn and redis_conn.ping())
            health_status["services"]["redis"] = {
                "status": "ok" if redis_ok else "unavailable",
                "connected": redis_ok
            }
        except Exception as e:
            health_status["services"]["redis"] = {
                "status": "error",
                "error": str(e)[:100]
            }
        
        # Check Queue
        health_status["services"]["queue"] = {
            "status": "ok" if task_queue else "unavailable",
            "available": bool(task_queue)
        }
        
        # Check database
        try:
            from python_files.models import get_search, list_searches
            # Try a simple query
            test_searches = list_searches(1)
            health_status["services"]["database"] = {
                "status": "ok",
                "accessible": True
            }
        except Exception as e:
            health_status["services"]["database"] = {
                "status": "error",
                "error": str(e)[:100]
            }
        
        # Determine overall status
        all_ok = all(
            svc.get("status") == "ok" 
            for svc in health_status["services"].values()
        )
        
        if not all_ok:
            health_status["status"] = "degraded"
        
        status_code = 200 if health_status["status"] == "ok" else 503
        return jsonify(health_status), status_code
    
    @app.route("/diag/ready")
    def ready() -> Any:
        """Readiness probe for Kubernetes/Docker."""
        try:
            # Check critical services
            redis_ok = bool(redis_conn and redis_conn.ping())
            
            if not redis_ok:
                return jsonify({"status": "not ready", "reason": "Redis unavailable"}), 503
            
            return jsonify({
                "status": "ready",
                "timestamp": datetime.now(UTC).isoformat() + "Z"
            }), 200
        except Exception as e:
            app.logger.error(f"Readiness check failed: {e}")
            return jsonify({
                "status": "not ready",
                "error": str(e)[:100]
            }), 503
    
    @app.route("/diag/live")
    def live() -> Any:
        """Liveness probe - always returns OK if app is running."""
        return jsonify({
            "status": "alive",
            "timestamp": datetime.now(UTC).isoformat() + "Z"
        }), 200


if __name__ == "__main__":
    app = create_app(Config)

    # Configure CORS for local development
    cors_origins = ["http://localhost:5000", "http://127.0.0.1:5000", "http://0.0.0.0:5000"]
    
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": cors_origins,
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type"],
                "supports_credentials": True,
            },
            r"/socket.io/*": {
                "origins": cors_origins,
                "supports_credentials": True,
            },
        },
    )

    register_diagnostics_routes(app)
    
    # Load scheduled scans on startup
    try:
        from python_files.scheduler import load_all_scheduled_scans
        # Pass app instance to ensure proper context
        load_all_scheduled_scans(app)
        app.logger.info("✅ Scheduled scans loaded")
    except Exception as e:
        app.logger.warning(f"⚠️ Could not load scheduled scans: {e}")

    # Initialize Tor manager in background (non-blocking)
    def init_tor_manager():
        """Initialize Tor manager in background thread."""
        try:
            from python_files.tor_manager import get_tor_manager
            app.logger.info("🔄 Initializing Tor manager...")
            tor_manager = get_tor_manager(auto_start=True)
            if tor_manager.ensure_circuit():
                app.logger.info("✅ Tor manager initialized successfully")
            else:
                app.logger.warning("⚠️ Tor manager initialized but circuit not available (will retry when needed)")
        except Exception as e:
            app.logger.warning(f"⚠️ Could not initialize Tor manager: {e}")

    # Start Tor initialization in background thread
    tor_thread = threading.Thread(target=init_tor_manager, daemon=True, name="tor-init")
    tor_thread.start()

    # Start RQ worker in separate process if Redis is available
    def start_rq_worker_process():
        """
        Start an RQ worker in a separate process.

        Using a separate process avoids the 'signal only works in main thread'
        issue on Windows and keeps the Flask dev server responsive.
        """
        try:
            import time
            time.sleep(2)  # Give Redis a moment to be ready

            queue_name = app.config.get("RQ_QUEUE_NAME", "donna_searches")
            app.logger.info(f"🚀 Starting RQ worker process for queue: {queue_name}")

            # Ensure Redis is reachable before spawning worker
            redis_url = app.config.get("REDIS_URL")
            try:
                test_redis = Redis.from_url(redis_url, socket_connect_timeout=5)
                test_redis.ping()
            except Exception as redis_error:
                app.logger.warning(f"⚠️ Redis not ready for RQ worker: {redis_error}")
                return

            # Spawn worker process using the rq CLI module
            # Equivalent to: rq worker donna_searches
            cmd = [sys.executable, "-m", "rq", "worker", queue_name]
            subprocess.Popen(
                cmd,
                stdout=None,
                stderr=None,
                stdin=subprocess.DEVNULL,
            )

            app.logger.info(f"✅ RQ worker process started successfully (Platform: {platform.system()})")
        except Exception as e:
            app.logger.warning(f"⚠️ Could not start RQ worker process: {e}")
            app.logger.info("ℹ️ App will use threading fallback for background tasks")

    # Only start RQ worker once in the reloader child process (if debug enabled)
    is_debug = app.config.get("DEBUG", False)
    is_reloader_child = os.environ.get("WERKZEUG_RUN_MAIN") == "true"

    if task_queue:
        if (not is_debug) or is_reloader_child:
            worker_thread = threading.Thread(
                target=start_rq_worker_process,
                daemon=True,
                name="rq-worker-process-spawner",
            )
            worker_thread.start()
            app.logger.info("🔄 RQ worker process spawner thread started")
        else:
            app.logger.info("ℹ️ Skipping RQ worker start in initial reloader process")
    else:
        app.logger.info("ℹ️ RQ worker not started (Redis not available, will use threading)")

    port = int(os.environ.get("PORT", 5000))
    # Note: use_reloader can cause Socket.IO connection drops during development
    # If you experience connection issues, set FLASK_ENV=production or disable reloader
    socketio.run(
        app,
        host="0.0.0.0",
        port=port,
        debug=app.config.get("DEBUG", False),
        use_reloader=app.config.get("DEBUG", False),
    )
