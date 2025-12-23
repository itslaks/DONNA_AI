# DONNA AI Setup Guide

## Overview

DONNA AI is an advanced dual-source intelligence gathering system with comprehensive features for OSINT operations.

## Critical Fixes Implemented

### 1. ✅ Database Persistence
- **Fixed**: Replaced in-memory `_searches = {}` dictionary with SQLAlchemy database
- **Database Options**:
  - **PostgreSQL** (Recommended for production): Set `DATABASE_URL=postgresql://user:password@localhost/donna_ai`
  - **SQLite** (Development): Default, uses `donna_ai.db` file
- **Access**: Database can be accessed directly through Python using SQLAlchemy ORM

### 2. ✅ Authentication System
- **Fixed**: Added Flask-Login authentication with user management
- **Features**:
  - User registration and login
  - Role-based access control (user, admin, analyst)
  - API key authentication for programmatic access
  - Session management
- **Default Admin**: `admin` / `admin123` (change immediately!)

### 3. ✅ Scalability Improvements
- **Fixed**: Replaced threading with proper RQ (Redis Queue) for background tasks
- **Benefits**:
  - Non-blocking search execution
  - Better resource management
  - Horizontal scaling support
  - Job persistence across restarts

### 4. ✅ Core Features Added
- **Blockchain Tracing**: Cryptocurrency transaction analysis
- **ML Duplicate Detection**: Semantic similarity-based deduplication
- **Scheduled Scans**: Automated continuous monitoring
- **Enhanced Entity Extraction**: IPs, domains, emails, credentials, etc.

### 5. ✅ Enhanced UI/UX Features
- **Premium Animations**: 40+ custom animation types with GPU acceleration
- **Performance Monitoring**: Real-time FPS tracking and auto-optimization
- **Copy/Paste Functionality**: Comprehensive clipboard management with history
- **Quick Features**: Auto-save, bookmarks, templates, drag-and-drop, and more
- **Interactive Effects**: 3D tilt, magnetic hover, ripple effects, particle backgrounds

## Installation

### Prerequisites
- Python 3.8+
- Redis (for task queue)
- PostgreSQL (optional, for production) or SQLite (default)
- Tor (optional, for dark web searches)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment

Create a `.env` file:

```env
# Database
DATABASE_URL=sqlite:///donna_ai.db
# For PostgreSQL: DATABASE_URL=postgresql://user:password@localhost/donna_ai

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key-here-change-this

# AI Provider
GEMINI_API_KEY=your-gemini-api-key
AI_PROVIDER_MODE=cloud

# Tor (optional)
TOR_ENABLED=1
TOR_SOCKS_PORT=9050
```

### Step 3: Initialize Database

**Note**: Database initialization is now automatic when using the startup scripts!

For manual initialization:
```bash
python python_files/init_db.py
```

This will:
- Create all database tables
- Create default admin user (username: `admin`, password: `admin123`)

**Automatic Initialization**: The `start_windows.bat` script now automatically initializes the database (Step 4/5)

### Step 4: Start Redis

**Windows:**
```bash
# Download Redis for Windows or use WSL
redis-server
```

**Linux/Mac:**
```bash
redis-server
```

### Step 5: Start the Application

```bash
python app.py
```

Or use the provided startup scripts:
- Windows: `starter files/start_windows.bat`
- Linux: `starter files/start_linux.sh`
- Mac: `starter files/start_mac.sh`

### Step 6: Access the Application

Open your browser to: `http://localhost:5000`

## Database Access

### Using Python

```python
from app import create_app
from python_files.config import Config
from python_files.database import db
from python_files.models import SearchRecord, User

app = create_app(Config)

with app.app_context():
    # Query searches
    searches = SearchRecord.query.filter_by(status='completed').all()
    
    # Query users
    users = User.query.all()
    
    # Create new search
    search = SearchRecord(
        id='test-123',
        query='test query',
        mode='both',
        status='queued'
    )
    db.session.add(search)
    db.session.commit()
```

### Using SQL (PostgreSQL)

```sql
-- Connect to database
psql -U username -d donna_ai

-- Query searches
SELECT * FROM search_records WHERE status = 'completed';

-- Query users
SELECT * FROM users;
```

### Using SQLite

```bash
sqlite3 donna_ai.db

-- Query searches
SELECT * FROM search_records WHERE status = 'completed';
```

## API Authentication

### Session-Based (Browser)

1. Login via `/api/auth/login` with username/password
2. Session cookie is automatically set
3. All subsequent requests are authenticated

### API Key (Programmatic)

1. Get API key from user profile
2. Include in requests:
   ```
   X-API-Key: your-api-key-here
   ```
   Or as query parameter:
   ```
   ?api_key=your-api-key-here
   ```

## New Features

### Blockchain Tracing

```python
POST /api/blockchain/trace
{
    "address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
    "currency": "bitcoin"
}
```

### Scheduled Scans

```python
POST /api/scheduled-scans
{
    "name": "Daily Threat Scan",
    "query": "data breach",
    "mode": "both",
    "schedule_type": "daily",
    "alert_on_findings": true,
    "alert_keywords": ["breach", "leak", "exposed"]
}
```

### System Statistics

```python
GET /api/system/stats
# Returns: total searches, users, entities, scheduled scans, etc.
```

### Feature Status

```python
GET /api/features/status
# Returns: Available features based on user role
```

## 🎨 UI/UX Features

### Copy/Paste Functionality

**Automatic Copy Buttons**:
- Hover over URLs, code blocks, or search results to see copy buttons
- One-click copy with visual feedback

**Keyboard Shortcuts**:
- `Ctrl/Cmd + Shift + C`: Copy current page URL
- `Ctrl/Cmd + Shift + V`: Paste and search
- `Ctrl/Cmd + K` then `Shift`: Clipboard history menu

**Clipboard History**:
- Automatically saves last 50 copied items
- Access via keyboard shortcut
- Persists across sessions

**Right-Click Context Menu**:
- Copy, Copy as URL, Search this, Add to notes
- Appears on text selection

### Quick Features

**Auto-Save Search Drafts**:
- Automatically saves search input as you type
- Restores when you return to the page

**Quick Search from Selection**:
- Double-click any text to search it instantly

**Bookmarks/Favorites**:
- Bookmark any search result
- Access via `Ctrl/Cmd + B`
- Persistent storage

**Quick Filters**:
- Filter buttons appear with results
- Filter by: All, Dark Web, Surface, Recent

**Drag and Drop**:
- Drop text to search
- Drop text files to search content

**Quick Templates**:
- Pre-defined search templates
- Custom templates support
- Quick access button (bottom-right)

**Quick Actions Menu**:
- `Ctrl/Cmd + .`: Open quick actions
- Shortcuts to common actions

### Premium Animations

**40+ Animation Types**:
- Elliptic animations (slide-in with elliptic motion)
- Rotation animations (rotate-scale combinations)
- Flip animations (diagonal flip effects)
- Swing animations (3D swing effects)
- Slit animations (slit-in effects)
- Fold animations (fold-in effects)
- Zoom animations (enhanced zoom with directions)
- Fade animations (big fade effects)

**Usage**:
```html
<div class="animate-slide-elliptic-top">Content</div>
<div class="animate-rotate-scale-up">Content</div>
<div class="animate-swing-top">Content</div>
```

### Performance Monitoring

**Automatic Features**:
- Real-time FPS tracking
- Active animation counting
- Auto-optimization when FPS < 30
- Low-end device detection
- Respects `prefers-reduced-motion`

**Performance Controls**:
- `Ctrl/Cmd + Shift + P`: Toggle performance panel
- Real-time metrics display
- Manual quality control API

**API Usage**:
```javascript
// Set animation quality
window.animationPerformanceMonitor.setAnimationQuality('high'); // or 'medium', 'low', 'off'

// Get metrics
const metrics = window.animationPerformanceMonitor.getMetrics();
console.log(`FPS: ${metrics.fps}, Animations: ${metrics.activeAnimations}`);
```

### Interactive Effects

- **3D Tilt Effects**: Cards tilt on hover
- **Magnetic Hover**: Buttons respond to mouse movement
- **Ripple Effects**: Click feedback animations
- **Particle Background**: Subtle particle effects
- **Border Glow**: Hover effects on cards
- **Scroll Animations**: Elements animate on scroll

## Troubleshooting

### Database Connection Issues

- **SQLite**: Ensure write permissions in application directory
- **PostgreSQL**: Check connection string and credentials
- **Migration errors**: Run `flask db upgrade` to apply migrations

### Redis Connection Issues

- Ensure Redis is running: `redis-cli ping` should return `PONG`
- Check `REDIS_URL` in `.env` file
- Application will fall back to threading if Redis is unavailable

### Authentication Issues

- Clear browser cookies and try again
- Check `SECRET_KEY` is set in `.env`
- Verify user exists in database

## Production Deployment

1. **Use PostgreSQL** instead of SQLite
2. **Set strong SECRET_KEY** in environment
3. **Enable HTTPS** and set `SESSION_COOKIE_SECURE=1`
4. **Use Redis** for task queue and caching
5. **Set up proper logging** and monitoring
6. **Change default admin password** immediately
7. **Configure rate limiting** for API endpoints
8. **Set up backup** for database

## Security Notes

- All routes now require authentication by default
- API keys provide programmatic access
- Passwords are hashed using Werkzeug
- Session cookies are HTTP-only and secure in production
- Database stores all search history persistently

## Support

For issues or questions, check the logs in the `logs/` directory.

