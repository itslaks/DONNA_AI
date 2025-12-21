"""
collaboration.py
Real-time collaboration features for DONNA AI.

Enables shared search sessions, comments, annotations, and live updates.
"""

from __future__ import annotations

import json
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from collections import defaultdict

from python_files.config import Config


class CollaborationManager:
    """
    Manages real-time collaboration features:
    - Shared search sessions
    - Comments and annotations
    - Live user presence
    - Collaborative filtering and tagging
    """
    
    def __init__(self):
        # In-memory storage (could be moved to Redis for production)
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.comments: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.annotations: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.presence: Dict[str, Dict[str, Any]] = {}  # search_id -> {user_id: last_seen}
        self.tags: Dict[str, List[str]] = defaultdict(list)
        self.shared_searches: Dict[str, Dict[str, Any]] = {}
    
    def create_shared_session(self, search_id: str, owner_id: str, query: str) -> Dict[str, Any]:
        """Create a shared search session."""
        session_data = {
            "search_id": search_id,
            "owner_id": owner_id,
            "query": query,
            "created_at": datetime.now().isoformat(),
            "participants": [owner_id],
            "is_public": False,
            "share_token": self._generate_share_token(search_id)
        }
        
        self.sessions[search_id] = session_data
        self.shared_searches[search_id] = session_data
        
        return session_data
    
    def join_session(self, search_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Join a shared search session."""
        if search_id not in self.sessions:
            return None
        
        session = self.sessions[search_id]
        if user_id not in session["participants"]:
            session["participants"].append(user_id)
        
        # Update presence
        if search_id not in self.presence:
            self.presence[search_id] = {}
        self.presence[search_id][user_id] = time.time()
        
        return session
    
    def leave_session(self, search_id: str, user_id: str):
        """Leave a shared search session."""
        if search_id in self.presence and user_id in self.presence[search_id]:
            del self.presence[search_id][user_id]
    
    def add_comment(self, search_id: str, user_id: str, result_id: str, comment: str) -> Dict[str, Any]:
        """Add a comment to a search result."""
        comment_data = {
            "id": f"comment_{int(time.time() * 1000)}",
            "search_id": search_id,
            "result_id": result_id,
            "user_id": user_id,
            "comment": comment,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        self.comments[search_id].append(comment_data)
        return comment_data
    
    def get_comments(self, search_id: str, result_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get comments for a search or specific result."""
        all_comments = self.comments.get(search_id, [])
        if result_id:
            return [c for c in all_comments if c.get("result_id") == result_id]
        return all_comments
    
    def add_annotation(self, search_id: str, user_id: str, result_id: str, 
                       annotation_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add an annotation to a search result."""
        annotation_data = {
            "id": f"annotation_{int(time.time() * 1000)}",
            "search_id": search_id,
            "result_id": result_id,
            "user_id": user_id,
            "type": annotation_type,  # 'highlight', 'tag', 'note', 'flag'
            "data": data,
            "created_at": datetime.now().isoformat()
        }
        
        self.annotations[search_id].append(annotation_data)
        return annotation_data
    
    def get_annotations(self, search_id: str, result_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get annotations for a search or specific result."""
        all_annotations = self.annotations.get(search_id, [])
        if result_id:
            return [a for a in all_annotations if a.get("result_id") == result_id]
        return all_annotations
    
    def add_tag(self, search_id: str, tag: str, user_id: str):
        """Add a tag to a search session."""
        if search_id not in self.tags:
            self.tags[search_id] = []
        
        if tag not in self.tags[search_id]:
            self.tags[search_id].append(tag)
    
    def get_tags(self, search_id: str) -> List[str]:
        """Get tags for a search session."""
        return self.tags.get(search_id, [])
    
    def get_presence(self, search_id: str) -> List[Dict[str, Any]]:
        """Get active users in a search session."""
        if search_id not in self.presence:
            return []
        
        active_users = []
        current_time = time.time()
        for user_id, last_seen in self.presence[search_id].items():
            # Consider active if seen in last 5 minutes
            if current_time - last_seen < 300:
                active_users.append({
                    "user_id": user_id,
                    "last_seen": last_seen,
                    "is_active": True
                })
        
        return active_users
    
    def update_presence(self, search_id: str, user_id: str):
        """Update user presence in a session."""
        if search_id not in self.presence:
            self.presence[search_id] = {}
        self.presence[search_id][user_id] = time.time()
    
    def share_search(self, search_id: str, is_public: bool = False) -> Dict[str, Any]:
        """Share a search session."""
        if search_id not in self.sessions:
            return {}
        
        session = self.sessions[search_id]
        session["is_public"] = is_public
        
        if is_public:
            session["share_token"] = self._generate_share_token(search_id)
        
        return session
    
    def get_shared_search(self, share_token: str) -> Optional[Dict[str, Any]]:
        """Get a shared search by token."""
        for search_id, session in self.shared_searches.items():
            if session.get("share_token") == share_token and session.get("is_public"):
                return session
        return None
    
    def _generate_share_token(self, search_id: str) -> str:
        """Generate a share token for a search."""
        import hashlib
        token = hashlib.sha256(f"{search_id}_{time.time()}".encode()).hexdigest()[:16]
        return token
    
    def get_session_summary(self, search_id: str) -> Dict[str, Any]:
        """Get a summary of collaboration activity for a session."""
        return {
            "search_id": search_id,
            "participants": len(self.presence.get(search_id, {})),
            "comments_count": len(self.comments.get(search_id, [])),
            "annotations_count": len(self.annotations.get(search_id, [])),
            "tags": self.tags.get(search_id, []),
            "active_users": self.get_presence(search_id)
        }


# Global instance
_collab_manager = None

def get_collaboration_manager() -> CollaborationManager:
    """Get or create global collaboration manager instance."""
    global _collab_manager
    if _collab_manager is None:
        _collab_manager = CollaborationManager()
    return _collab_manager

