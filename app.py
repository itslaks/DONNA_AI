"""
DONNA AI – Intelligence OSINT Platform
Core application entrypoint.

Responsibilities:
- Flask application factory
- WebSocket (Socket.IO) setup for realtime search updates
- Background task queue (RQ + Redis) for long-running searches
- Session management and search history scaffolding
- Blueprint registration for API + UI
"""

import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from flask_cors import CORS

from flask import (
    Flask,
    g,
    jsonify,
    render_template,
    request,
    session,
)
from flask_socketio import SocketIO, emit, join_room, leave_room
from redis import Redis
from rq import Queue

try:
    from config import Config  # central configuration module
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


socketio: SocketIO = SocketIO(
    async_mode="threading",
    cors_allowed_origins="*",
)

redis_conn: Optional[Redis] = None
task_queue: Optional[Queue] = None


def create_app(config_class: type = Config) -> Flask:
    """
    Application factory for DONNA AI.

    - Loads configuration
    - Initializes Socket.IO and task queue
    - Registers blueprints and routes
    - Sets up request/session hooks
    """
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
    )
    app.config.from_object(config_class)

    _configure_logging(app)
    _configure_redis_and_queue(app)
    _configure_socketio(app)
    _register_blueprints(app)
    _register_request_hooks(app)
    _register_error_handlers(app)
    _register_cli(app)

    return app


def _configure_logging(app: Flask) -> None:
    """Configure structured, level-based logging."""
    log_level = logging.DEBUG if app.config.get("DEBUG") else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s :: %(message)s",
    )
    app.logger.setLevel(log_level)
    app.logger.info("DONNA AI starting up with log level %s", logging.getLevelName(log_level))


def _configure_redis_and_queue(app: Flask) -> None:
    """Initialize Redis connection and RQ background task queue."""
    global redis_conn, task_queue

    redis_url = app.config.get("REDIS_URL")
    queue_name = app.config.get("RQ_QUEUE_NAME", "donna_searches")

    redis_conn = Redis.from_url(redis_url)
    task_queue = Queue(name=queue_name, connection=redis_conn)

    app.extensions["redis"] = redis_conn
    app.extensions["task_queue"] = task_queue

    app.logger.info("Connected to Redis at %s, using RQ queue '%s'", redis_url, queue_name)


def _configure_socketio(app: Flask) -> None:
    """
    Initialize Socket.IO for realtime communication.

    Uses optional Redis message queue for multi-process deployments.
    """
    message_queue = app.config.get("SOCKETIO_MESSAGE_QUEUE")
    if message_queue:
        socketio.init_app(app, message_queue=message_queue)
        app.logger.info("Socket.IO initialized with message queue %s", message_queue)
    else:
        socketio.init_app(app)
        app.logger.info("Socket.IO initialized without external message queue")


def _register_blueprints(app: Flask) -> None:
    """
    Register all blueprints.

    - `api_bp` will serve the REST API under `/api`
    - The root view renders the main OSINT console UI
    """
    try:
        from api.routes import api_bp  # type: ignore
    except ImportError:
        api_bp = None
        app.logger.warning("api.routes.api_bp not found yet; API routes will be unavailable")

    if api_bp is not None:
        app.register_blueprint(api_bp, url_prefix="/api")

    @app.route("/")
    def index() -> str:
        """Render the main OSINT research console UI."""
        return render_template("index.html")


def _register_request_hooks(app: Flask) -> None:
    """Set up session, search history, and request-level helpers."""

    @app.before_request
    def ensure_session_and_context() -> None:
        session.permanent = True

        if "search_history" not in session:
            session["search_history"] = []

        g.request_start = datetime.utcnow()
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
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.socket.io; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "img-src 'self' data:; "
            "connect-src 'self' ws: wss: http: https:; "
            "font-src 'self' data: https://fonts.gstatic.com https://cdnjs.cloudflare.com;"
        )
        response.headers.setdefault("Content-Security-Policy", csp)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("X-XSS-Protection", "1; mode=block")

        start: Optional[datetime] = getattr(g, "request_start", None)
        if start is not None:
            duration_ms = (datetime.utcnow() - start).total_seconds() * 1000
            app.logger.debug(
                "Completed %s %s in %.2fms [request_id=%s]",
                request.method,
                request.path,
                duration_ms,
                getattr(g, "request_id", "-"),
            )
        return response


def _register_error_handlers(app: Flask) -> None:
    """JSON-friendly error responses for API; friendly page for UI."""

    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Not found", "status": 404}), 404
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.exception("Unhandled server error")
        if request.path.startswith("/api/"):
            return jsonify({"error": "Internal server error", "status": 500}), 500
        return render_template("errors/500.html"), 500


def _register_cli(app: Flask) -> None:
    """Custom CLI commands for diagnostics and background queue management."""

    @app.cli.command("list-search-history")
    def list_search_history() -> None:
        app.logger.info("Search history is session-based; persistent models will be in models.py")


def record_search_in_session(
    query: str,
    scope: str,
    search_id: str,
    status: str = "queued",
) -> None:
    """Append a single search record into the user's session-scoped history."""
    history: List[Dict[str, Any]] = session.get("search_history", [])
    history_entry = {
        "id": search_id,
        "query": query,
        "scope": scope,
        "status": status,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    history.insert(0, history_entry)
    session["search_history"] = history[:50]


def update_search_status_in_session(search_id: str, status: str) -> None:
    """Update status of a search record in session history."""
    history: List[Dict[str, Any]] = session.get("search_history", [])
    changed = False
    for item in history:
        if item.get("id") == search_id:
            item["status"] = status
            changed = True
            break
    if changed:
        session["search_history"] = history


def _build_request_id() -> str:
    """Generate a lightweight request ID."""
    return f"req-{int(datetime.utcnow().timestamp() * 1000)}"


@socketio.on("connect")
def handle_connect():
    """Client established a WebSocket connection."""
    emit("connection_ack", {"message": "Connected to DONNA AI realtime channel"})


@socketio.on("disconnect")
def handle_disconnect():
    """Handle WebSocket disconnects."""
    # Socket.IO handles room cleanup automatically
    pass


@socketio.on("join_search_room")
def handle_join_search_room(data):
    """
    Subscribe client to realtime updates for a specific search.

    Payload:
    {
        "search_id": "abc123"
    }
    """
    search_id = (data or {}).get("search_id")
    if not search_id:
        emit("error", {"message": "search_id is required to join a search room"})
        return

    room = _search_room_name(search_id)
    join_room(room)
    emit("joined_search_room", {"room": room, "search_id": search_id})


@socketio.on("leave_search_room")
def handle_leave_search_room(data):
    """Unsubscribe client from a search room."""
    search_id = (data or {}).get("search_id")
    if not search_id:
        return

    room = _search_room_name(search_id)
    leave_room(room)
    emit("left_search_room", {"room": room, "search_id": search_id})


def emit_search_progress(
    search_id: str,
    payload: Dict[str, Any],
    event: str = "search_progress",
) -> None:
    """
    Helper for background jobs to emit progress updates.

    Intended for use by `search_orchestrator` and RQ workers.
    """
    room = _search_room_name(search_id)
    socketio.emit(event, payload, room=room)


def _search_room_name(search_id: str) -> str:
    """Consistent naming convention for search-specific Socket.IO rooms."""
    return f"search::{search_id}"


def register_diagnostics_routes(app: Flask) -> None:
    """Optional diagnostics endpoints under `/diag`."""

    @app.route("/diag/health")
    def health() -> Any:
        return jsonify(
            {
                "status": "ok",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "redis": bool(redis_conn and redis_conn.ping()),
                "queue": bool(task_queue),
            }
        )


if __name__ == "__main__":
    app = create_app(Config)
    CORS(app)
    register_diagnostics_routes(app)
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)