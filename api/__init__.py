from flask import Blueprint

# Root blueprint for all REST API endpoints
api_bp = Blueprint("api", __name__)

from . import routes  # noqa: E402,F401


