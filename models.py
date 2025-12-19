"""
Persistence models for DONNA AI.

Currently a lightweight placeholder; can be wired into SQLAlchemy or another ORM.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional


class SearchRecord:
    """In-memory placeholder for a persisted search record."""

    def __init__(self, search_id: str, query: str, mode: str) -> None:
        self.id = search_id
        self.query = query
        self.mode = mode
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.status = "queued"
        self.summary: Dict[str, Any] = {}
        self.results: List[Dict[str, Any]] = []
        self.entities: Dict[str, Any] = {}
        self.statistics: Dict[str, Any] = {}
        self.report: Dict[str, Any] = {}
        self.error: Optional[str] = None

    def update_status(self, status: str) -> None:
        """Update search status."""
        self.status = status
        self.updated_at = datetime.utcnow()

    def update_results(self, results: List[Dict[str, Any]]) -> None:
        """Update search results."""
        self.results = results
        self.updated_at = datetime.utcnow()

    def update_report(self, report: Dict[str, Any]) -> None:
        """Update intelligence report."""
        self.report = report
        self.updated_at = datetime.utcnow()

    def update_entities(self, entities: Dict[str, Any]) -> None:
        """Update extracted entities."""
        self.entities = entities
        self.updated_at = datetime.utcnow()

    def update_statistics(self, statistics: Dict[str, Any]) -> None:
        """Update statistics."""
        self.statistics = statistics
        self.updated_at = datetime.utcnow()

    def mark_error(self, error_msg: str) -> None:
        """Mark search as failed with error."""
        self.status = "failed"
        self.error = error_msg
        self.updated_at = datetime.utcnow()

    def mark_completed(self) -> None:
        """Mark search as completed."""
        self.status = "completed"
        self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "id": self.id,
            "query": self.query,
            "mode": self.mode,
            "created_at": self.created_at.isoformat() + "Z",
            "updated_at": self.updated_at.isoformat() + "Z",
            "status": self.status,
            "summary": self.summary,
            "results_count": len(self.results),
            "entities_summary": self.entities.get("summary", {}),
            "statistics": self.statistics,
            "error": self.error,
        }

    def to_full_dict(self) -> Dict[str, Any]:
        """Convert to full dictionary with all data."""
        base = self.to_dict()
        base.update({
            "results": self.results,
            "entities": self.entities,
            "report": self.report,
        })
        return base


# In-memory storage for development (replace with database in production)
_search_storage: Dict[str, SearchRecord] = {}


def save_search(record: SearchRecord) -> None:
    """Save search record to storage."""
    _search_storage[record.id] = record


def get_search(search_id: str) -> Optional[SearchRecord]:
    """Retrieve search record by ID."""
    return _search_storage.get(search_id)


def list_searches(limit: int = 50) -> List[SearchRecord]:
    """List recent searches."""
    records = sorted(
        _search_storage.values(),
        key=lambda r: r.created_at,
        reverse=True
    )
    return records[:limit]


def delete_search(search_id: str) -> bool:
    """Delete search record."""
    if search_id in _search_storage:
        del _search_storage[search_id]
        return True
    return False