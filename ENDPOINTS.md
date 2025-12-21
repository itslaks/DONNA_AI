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

---

## WebSocket Events

### Client → Server
- `connect` - Establish connection
- `disconnect` - Close connection

### Server → Client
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
- [x] Export functionality working
- [x] History endpoint returns proper format

---

## Notes

- All API calls use `credentials: 'same-origin'` for session cookies
- Error responses follow format: `{"error": "message"}`
- Success responses include `"success": true` where applicable
- Performance metrics are optional and may not be present in all responses
- Cache stats are only available when caching is enabled

