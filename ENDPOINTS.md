# API Endpoints Documentation

## Frontend-Backend Endpoint Mapping

This document ensures all endpoints are properly aligned between frontend and backend.

### Search Endpoints

| Frontend Method | Backend Route | Method | Description |
|----------------|---------------|--------|-------------|
| `API.startSearch(payload)` | `/api/search` | POST | Initiate a new search |
| `API.getSearchStatus(id)` | `/api/search/<search_id>/status` | GET | Get search status and results |
| `API.getHistory()` | `/api/search/history` | GET | Get search history |

### Export Endpoints

| Frontend Method | Backend Route | Method | Description |
|----------------|---------------|--------|-------------|
| `API.export(format, report, table)` | `/api/export` | POST | Export report in various formats |

### Provider Management

| Frontend Method | Backend Route | Method | Description |
|----------------|---------------|--------|-------------|
| `API.getProviders()` | `/api/providers` | GET | Get current AI provider configuration |
| `API.selectProvider(mode)` | `/api/providers/select` | POST | Change active AI provider mode |

### Performance & Cache

| Frontend Method | Backend Route | Method | Description |
|----------------|---------------|--------|-------------|
| `API.getPerformanceMetrics()` | `/api/performance/metrics` | GET | Get performance metrics and statistics |
| `API.clearCache()` | `/api/cache/clear` | POST | Clear all caches |

### Collaboration (WebSocket + REST)

| Frontend Method | Backend Route | Method | Description |
|----------------|---------------|--------|-------------|
| `socket.emit('create_shared_session')` | WebSocket | - | Create a shared search session |
| `socket.emit('join_shared_session')` | WebSocket | - | Join an existing shared session |
| `socket.emit('add_comment')` | WebSocket | - | Add a comment to a search result |
| `socket.emit('add_annotation')` | WebSocket | - | Add an annotation to a search result |
| `fetch('/api/collaboration/session/<id>')` | `/api/collaboration/session/<search_id>` | GET | Get collaboration session information |
| `fetch('/api/collaboration/share')` | `/api/collaboration/share` | POST | Share a search session |

### AI Actions

| Frontend Method | Backend Route | Method | Description |
|----------------|---------------|--------|-------------|
| `fetch('/api/ai-action')` | `/api/ai-action` | POST | Perform AI action on a source (summarize, elaborate, etc.) |

---

## Request/Response Formats

### POST `/api/search`

**Request:**
```json
{
  "query": "data breach 2024",
  "mode": "both",
  "advanced": {
    "provider_mode": "cloud",
    "dark_limit": 25,
    "surface_limit": 40
  }
}
```

**Response:**
```json
{
  "job_id": "uuid",
  "search_id": "uuid",
  "status": "queued"
}
```

### GET `/api/search/<search_id>/status`

**Response:**
```json
{
  "search_id": "uuid",
  "query": "data breach 2024",
  "mode": "both",
  "status": "completed",
  "progress": 100,
  "phase": "completed",
  "message": "Intelligence gathering complete!",
  "result": {
    "query": "...",
    "mode": "...",
    "statistics": {...},
    "entities": {...},
    "sources": [...],
    "ai_report": {...},
    "performance_metrics": {...}
  },
  "performance_metrics": {...}
}
```

### GET `/api/search/history`

**Response:**
```json
{
  "items": [
    {
      "id": "uuid",
      "query": "...",
      "mode": "...",
      "status": "completed",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 10
}
```

### POST `/api/export`

**Request:**
```json
{
  "format": "pdf",
  "report": {...},
  "table": [...]
}
```

**Response:** Binary file download

### GET `/api/providers`

**Response:**
```json
{
  "active_mode": "cloud",
  "available_modes": ["cloud", "local"],
  "gemini_configured": true,
  "ollama_configured": true
}
```

### POST `/api/providers/select`

**Request:**
```json
{
  "provider_mode": "cloud"
}
```

**Response:**
```json
{
  "success": true,
  "active_mode": "cloud",
  "message": "Switched to cloud mode"
}
```

### GET `/api/performance/metrics`

**Response:**
```json
{
  "success": true,
  "performance_stats": {
    "full_search": {
      "count": 10,
      "avg_time": 45.2,
      "min_time": 30.1,
      "max_time": 60.5,
      "success_rate": 0.9,
      "error_rate": 0.1
    },
    "scrape_batch": {...},
    "extract_entities": {...}
  },
  "recent_metrics": [...],
  "cache_stats": {
    "search_cache": {
      "size": 150,
      "max_size": 500,
      "ttl": 1800
    },
    "scrape_cache": {...},
    "entity_cache": {...}
  }
}
```

### POST `/api/cache/clear`

**Response:**
```json
{
  "success": true,
  "message": "All caches cleared"
}
```

### GET `/api/collaboration/session/<search_id>`

**Response:**
```json
{
  "search_id": "uuid",
  "owner_id": "user_id",
  "query": "...",
  "created_at": "2024-01-01T00:00:00Z",
  "participants": ["user_id1", "user_id2"],
  "is_public": false,
  "share_token": "token_string"
}
```

### POST `/api/collaboration/share`

**Request:**
```json
{
  "search_id": "uuid",
  "is_public": false
}
```

**Response:**
```json
{
  "success": true,
  "session": {
    "search_id": "uuid",
    "share_token": "token_string",
    "is_public": false
  },
  "share_token": "token_string"
}
```

### POST `/api/ai-action`

**Request:**
```json
{
  "action": "summarize",
  "source": {
    "title": "Source Title",
    "snippet": "Source content...",
    "url": "https://example.com"
  },
  "query": "optional search query"
}
```

**Response:**
```json
{
  "success": true,
  "result": "AI-generated summary or analysis",
  "action": "summarize"
}
```

**Available Actions:**
- `summarize` - Summarize content in 2-3 sentences
- `elaborate` - Provide more details
- `simplify` - Explain in simple terms
- `keypoints` - Extract key points
- `explain` - Explain what the content is about

---

## WebSocket Events

### Client → Server
- `connect` - Establish connection
- `disconnect` - Close connection
- `join_search_room` - Join search-specific room for progress updates
  ```json
  { "search_id": "uuid" }
  ```
- `leave_search_room` - Leave search room
- `create_shared_session` - Create a shared search session for collaboration
  ```json
  { "search_id": "uuid", "query": "..." }
  ```
- `join_shared_session` - Join an existing shared session
  ```json
  { "search_id": "uuid" }
  ```
- `add_comment` - Add a comment to a search result
  ```json
  { "search_id": "uuid", "result_id": "id", "comment": "..." }
  ```
- `add_annotation` - Add an annotation to a search result
  ```json
  { "search_id": "uuid", "result_id": "id", "type": "note", "data": {...} }
  ```
- `update_presence` - Update user presence in a session
  ```json
  { "search_id": "uuid" }
  ```
- `get_comments` - Get comments for a search or result
  ```json
  { "search_id": "uuid", "result_id": "id" }
  ```

### Server → Client
- `connection_ack` - Connection confirmation
- `search_progress` - Real-time search progress updates
  ```json
  {
    "phase": "searching",
    "progress": 40,
    "message": "Found 25 results",
    "status": "running",
    "results_count": 25,
    "scraped_count": 10,
    "total_sources": 30,
    "entities_count": 5,
    "sources": [...],
    "performance_metrics": {...}
  }
  ```
- `shared_session_created` - Shared session created
- `joined_shared_session` - Successfully joined a shared session
- `user_joined_session` - Another user joined the session
- `comment_added` - New comment added to a result
- `annotation_added` - New annotation added to a result
- `presence_updated` - User presence updated
- `comments` - Comments for a search or result

---

## Integration Checklist

- [x] All frontend API methods use centralized `API` object
- [x] All backend routes properly handle requests
- [x] Error handling consistent across endpoints
- [x] Response formats match frontend expectations
- [x] Performance metrics included in search results
- [x] Cache stats available via API
- [x] Provider management fully integrated
- [x] WebSocket events include all necessary data
- [x] Export functionality working (8 formats: PDF, JSON, Markdown, CSV, XML, HTML, Excel, YAML)
- [x] History endpoint returns proper format
- [x] Collaboration endpoints documented and implemented
- [x] AI action endpoint for source analysis
- [x] All endpoints validated and tested

---

## Notes

- All API calls use `credentials: 'same-origin'` for session cookies
- Error responses follow format: `{"error": "message"}`
- Success responses include `"success": true` where applicable
- Performance metrics are optional and may not be present in all responses
- Cache stats are only available when caching is enabled

