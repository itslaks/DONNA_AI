"""
models.py
Data models for DONNA AI searches.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

class SearchRecord:
    def __init__(self, search_id: str, query: str, mode: str):
        self.id = search_id
        self.query = query
        self.mode = mode
        self.status = 'queued'
        self.created_at = datetime.utcnow()
        self.completed_at = None
        self.error = None
        self.result = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'query': self.query,
            'mode': self.mode,
            'status': self.status,
            'created_at': self.created_at.isoformat() + 'Z',
            'timestamp': self.created_at.isoformat() + 'Z'
        }
    
    def to_full_dict(self) -> Dict[str, Any]:
        data = self.to_dict()
        if self.result:
            data['result'] = self.result
        return data

# In-memory storage (replace with database in production)
_searches = {}

def save_search(record: SearchRecord) -> None:
    _searches[record.id] = record

def get_search(search_id: str) -> Optional[SearchRecord]:
    return _searches.get(search_id)

def list_searches(limit: int = 50) -> List[SearchRecord]:
    records = list(_searches.values())
    records.sort(key=lambda x: x.created_at, reverse=True)
    return records[:limit]