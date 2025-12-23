# DONNA AI - Complete User & Technical Manual

**Version:** 1.0.0  
**Last Updated:** 2024  
**Document Type:** Comprehensive Application Manual

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Problem Statement](#problem-statement)
3. [Solution Overview](#solution-overview)
4. [Architecture & Approach](#architecture--approach)
5. [Core Functionality](#core-functionality)
6. [Technical Specifications](#technical-specifications)
7. [User Guide](#user-guide)
8. [Developer Guide](#developer-guide)
9. [API Reference](#api-reference)
10. [Deployment Guide](#deployment-guide)
11. [Troubleshooting](#troubleshooting)
12. [Security & Privacy](#security--privacy)
13. [Appendix](#appendix)

---

## Executive Summary

**DONNA AI** (Dark Web & Open Network Navigation Assistant) is an advanced OSINT (Open Source Intelligence) intelligence gathering platform designed for cybersecurity researchers, threat intelligence analysts, investigative journalists, and security professionals. The platform enables comprehensive intelligence gathering from both surface web and dark web sources, providing AI-powered analysis, real-time collaboration, and professional report generation.

### Key Highlights

- **Dual-Mode Intelligence Gathering**: Simultaneous surface web and dark web searches
- **AI-Powered Analysis**: Multi-provider AI support (Cloud LLM and Local LLM)
- **Real-Time Processing**: WebSocket-based live progress updates
- **Professional Reporting**: 8 export formats with structured intelligence reports
- **Threat Intelligence Integration**: Automated IOC analysis and threat scoring
- **Collaborative Features**: Real-time shared sessions with comments and annotations
- **Performance Optimized**: Advanced caching, connection pooling, and ML-based relevance scoring
- **Database Persistence**: PostgreSQL/SQLite support with SQLAlchemy ORM
- **Authentication System**: Flask-Login with role-based access control
- **Enhanced UI/UX**: Premium animations, copy/paste, quick features, performance monitoring

---

## Problem Statement

### The Challenge

In today's digital landscape, security professionals and researchers face significant challenges when conducting intelligence gathering:

#### 1. **Fragmented Intelligence Sources**
- Information is scattered across multiple platforms (surface web, dark web, forums, marketplaces)
- No unified platform to search and analyze data from diverse sources
- Manual correlation of findings is time-consuming and error-prone

#### 2. **Dark Web Accessibility**
- Accessing dark web sources requires specialized tools (Tor, specialized browsers)
- Technical complexity prevents many researchers from effectively utilizing dark web intelligence
- Lack of automated tools for dark web search and analysis

#### 3. **Information Overload**
- Search results can number in thousands, making manual review impractical
- Difficulty identifying relevant and high-confidence findings
- No automated prioritization or relevance scoring

#### 4. **Analysis Bottlenecks**
- Manual analysis of intelligence data is slow and resource-intensive
- Lack of automated entity extraction (emails, IPs, domains, hashes)
- No structured reporting format for intelligence findings

#### 5. **Collaboration Limitations**
- Difficulty sharing findings with team members
- No real-time collaboration on intelligence analysis
- Lack of annotation and commenting capabilities on specific findings

#### 6. **Threat Intelligence Gaps**
- Manual checking of IOCs (Indicators of Compromise) across multiple platforms
- No automated threat intelligence enrichment
- Difficulty correlating findings with known threat databases

#### 7. **Reporting Inefficiencies**
- Time-consuming manual report generation
- Inconsistent report formats across different investigations
- Difficulty exporting data for further analysis or integration with other tools

### Target Users

- **Cybersecurity Researchers**: Conducting threat intelligence research
- **Security Analysts**: Investigating security incidents and breaches
- **Threat Intelligence Teams**: Building and maintaining threat databases
- **Investigative Journalists**: Researching digital evidence and leaks
- **Law Enforcement**: Conducting digital investigations (within legal authority)
- **Academic Researchers**: Studying cybersecurity trends and patterns
- **Corporate Security Teams**: Monitoring for data breaches and threats

---

## Solution Overview

### DONNA AI: A Comprehensive OSINT Platform

DONNA AI addresses all the challenges mentioned above through a unified, intelligent platform that:

#### 1. **Unified Intelligence Gathering**
- Single interface for searching both surface web and dark web
- Automated search across multiple engines simultaneously
- Unified result presentation and analysis

#### 2. **Automated Dark Web Access**
- Built-in Tor integration with automatic circuit management
- Embedded Tor support for seamless dark web access
- Automatic circuit renewal and health monitoring

#### 3. **Intelligent Result Processing**
- ML-based relevance scoring using TF-IDF and cosine similarity
- Automated entity extraction (emails, IPs, domains, hashes, URLs, etc.)
- Confidence scoring for all findings
- Automatic deduplication and normalization

#### 4. **AI-Powered Analysis**
- Multi-provider AI support (Gemini Cloud LLM and Ollama Local LLM)
- Automated report generation with executive summaries
- Pattern analysis and timeline extraction
- Intelligent recommendations based on findings

#### 5. **Real-Time Collaboration**
- Shared search sessions with live updates
- Comments and annotations on specific findings
- User presence tracking
- Collaborative filtering and tagging

#### 6. **Threat Intelligence Integration**
- Automated IOC analysis via VirusTotal, AbuseIPDB, OTX
- Threat scoring and indicator extraction
- Integration with multiple threat intelligence platforms
- Automated enrichment of discovered entities

#### 7. **Professional Reporting**
- 8 export formats: PDF, JSON, Markdown, CSV, XML, HTML, Excel, YAML
- Structured intelligence reports with source attribution
- Executive summaries and detailed findings
- Entity relationship mapping

#### 8. **Performance Optimization**
- Advanced LRU caching with TTL
- HTTP connection pooling
- Concurrent processing with configurable worker threads
- Performance monitoring and metrics collection

---

## Architecture & Approach

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Web UI     │  │  WebSocket   │  │   Analytics  │     │
│  │  (React-like)│  │   Client     │  │  Dashboard   │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
└─────────┼──────────────────┼──────────────────┼────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│                  Flask Application Layer                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   REST API   │  │  Socket.IO   │  │   Routes     │     │
│  │   Endpoints  │  │  WebSocket   │  │  Handler     │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
└─────────┼──────────────────┼──────────────────┼────────────┘
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼────────────┐
│              Business Logic Layer                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │   Search     │  │   Scraper    │  │   AI         │       │
│  │ Orchestrator │  │   Engine     │  │  Provider    │       │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘       │
│         │                  │                  │                │
│  ┌──────▼───────┐  ┌──────▼───────┐  ┌──────▼───────┐       │
│  │   Entity     │  │   Threat     │  │  Performance │       │
│  │  Processor   │  │ Intelligence │  │   Monitor    │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└───────────────────────────────────────────────────────────────┘
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼────────────┐
│              Infrastructure Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │     Redis    │  │     Tor      │  │   Cache      │     │
│  │   (Queue)    │  │   Manager    │  │  Manager    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└──────────────────────────────────────────────────────────────┘
```

### Design Principles

#### 1. **Modular Architecture**
- Separation of concerns: Each module has a single, well-defined responsibility
- Loose coupling: Modules communicate through well-defined interfaces
- High cohesion: Related functionality grouped together

#### 2. **Scalability**
- Threading-based background processing (Windows-compatible)
- Optional Redis Queue for distributed processing
- Connection pooling for efficient resource usage
- Caching layer to reduce redundant operations

#### 3. **Reliability**
- Comprehensive error handling at all layers
- Graceful degradation when services are unavailable
- Automatic fallbacks (AI provider fallback chain)
- Health monitoring and circuit breakers

#### 4. **Security-First**
- Input validation and sanitization
- XSS and injection attack prevention
- Secure session management
- Privacy-preserving local LLM option

#### 5. **User Experience**
- Real-time progress updates via WebSocket
- Responsive and intuitive UI
- Keyboard shortcuts for power users
- Comprehensive error messages

### Technology Stack

#### Backend
- **Framework**: Flask 3.0.0 (Python web framework)
- **WebSocket**: Flask-SocketIO 5.3.5
- **Task Queue**: RQ 1.15.1 (optional, with Redis)
- **Scraping**: BeautifulSoup4, Requests
- **AI**: Google Generative AI (Gemini), Ollama
- **Export**: ReportLab (PDF), OpenPyXL (Excel), PyYAML

#### Frontend
- **Core**: Vanilla JavaScript (ES6+ modules)
- **WebSocket**: Socket.IO client
- **Styling**: CSS3 with CSS Variables
- **Icons**: Font Awesome 6

#### Infrastructure
- **Cache**: In-memory LRU cache with TTL
- **Database**: In-memory storage (can be extended to SQLAlchemy)
- **Tor**: Embedded Tor support + Tor Browser integration

---

## Core Functionality

### 1. Intelligence Gathering

#### Search Modes

**Surface Web Search**
- Searches across multiple clearnet search engines
- DuckDuckGo integration
- Meta-search capabilities
- Configurable result limits

**Dark Web Search**
- Tor-enabled searches across .onion domains
- Multiple dark web search engines
- Automatic circuit management
- Health monitoring and recovery

**Dual Mode (Both)**
- Simultaneous surface and dark web searches
- Unified result presentation
- Cross-referencing capabilities

#### Search Process Flow

```
1. Query Submission
   ↓
2. Query Enhancement (optional)
   - Query expansion
   - Synonym generation
   - Related term extraction
   ↓
3. Search Execution
   ├─ Surface Web Search (parallel)
   └─ Dark Web Search (Tor-enabled, parallel)
   ↓
4. Result Normalization
   - Deduplication
   - URL normalization
   - Metadata extraction
   ↓
5. Relevance Scoring
   - ML-based TF-IDF scoring
   - Cosine similarity calculation
   - Result ranking
   ↓
6. Content Scraping
   - Concurrent fetching (configurable workers)
   - Anti-detection measures
   - Content extraction
   ↓
7. Entity Extraction
   - Emails, IPs, Domains
   - Hashes, URLs
   - MAC addresses, Cryptocurrency addresses
   - UUIDs
   ↓
8. Threat Intelligence Enrichment
   - VirusTotal lookups
   - AbuseIPDB queries
   - OTX integration
   - Threat scoring
   ↓
9. AI Analysis
   - Report generation
   - Pattern analysis
   - Timeline extraction
   - Recommendations
   ↓
10. Result Compilation
    - Structured report creation
    - Performance metrics collection
    - Final result assembly
```

### 2. Entity Extraction

#### Supported Entity Types

1. **Email Addresses**
   - Pattern: RFC 5322 compliant
   - Context-aware extraction
   - Deduplication

2. **IP Addresses**
   - IPv4 and IPv6 support
   - Private/public classification
   - Threat intelligence enrichment

3. **Domain Names**
   - FQDN extraction
   - Subdomain identification
   - TLD validation

4. **URLs**
   - Full URL extraction
   - Parameter parsing
   - Scheme validation

5. **File Hashes**
   - MD5, SHA1, SHA256
   - Pattern recognition
   - VirusTotal integration

6. **Cryptocurrency Addresses**
   - Bitcoin addresses
   - Ethereum addresses
   - Pattern validation

7. **MAC Addresses**
   - IEEE 802 format
   - Vendor identification

8. **UUIDs**
   - Standard UUID formats
   - Validation

### 3. AI-Powered Analysis

#### AI Provider Options

**Cloud LLM (Gemini)**
- Primary AI provider
- Advanced analysis capabilities
- Requires API key
- Automatic fallback to local LLM

**Local LLM (Ollama)**
- Privacy-focused option
- Runs entirely on-premise
- No data sent to external services
- Automatic fallback to deterministic reports

**Fallback Chain**
```
Cloud LLM (Gemini)
    ↓ (if fails)
Local LLM (Ollama)
    ↓ (if fails)
Deterministic Report Generator
    - Entity lists
    - Source metadata
    - Basic statistics
    - No AI synthesis
```

#### AI Analysis Features

- **Executive Summary**: High-level overview of findings
- **Dark Web Findings**: Structured analysis of dark web discoveries
- **Surface Web Findings**: Clearnet intelligence analysis
- **Pattern Analysis**: Temporal patterns, source mapping, entity relationships
- **Recommendations**: Actionable intelligence recommendations
- **Confidence Scoring**: Reliability assessment of findings

### 4. Threat Intelligence Integration

#### Supported Platforms

**VirusTotal**
- File hash analysis
- URL scanning
- Domain reputation
- IP address analysis

**AbuseIPDB**
- IP reputation scoring
- Abuse reports
- Geographic data
- ISP information

**OTX (AlienVault Open Threat Exchange)**
- Threat indicators
- Pulse information
- Related threats
- Attribution data

#### Threat Scoring

- **High (0.7-1.0)**: Significant threat indicators
- **Medium (0.4-0.7)**: Moderate concern
- **Low (0.0-0.4)**: Minimal threat indicators

### 5. Real-Time Collaboration

#### Features

- **Shared Sessions**: Multiple users can view the same search
- **Comments**: Add comments to specific findings
- **Annotations**: Mark and annotate results
- **Presence**: See who's currently viewing a session
- **Live Updates**: Real-time synchronization of changes

#### Use Cases

- Team investigations
- Peer review of findings
- Collaborative analysis
- Training and knowledge sharing

### 6. Performance Optimization

### 7. Database Persistence & Authentication (v2.0)
- **SQLAlchemy Database**: PostgreSQL/SQLite support with persistent storage
- **User Authentication**: Flask-Login with role-based access control
- **API Key Authentication**: Programmatic access support
- **Session Management**: Secure session handling

### 8. Enhanced UI/UX Features (v2.0)
- **Copy/Paste System**: Comprehensive clipboard management with history
- **Quick Features**: Auto-save, bookmarks, templates, drag-and-drop
- **Premium Animations**: 40+ custom animation types
- **Performance Monitoring**: Real-time FPS tracking and optimization
- **Interactive Effects**: 3D tilt, magnetic hover, ripple effects

### 9. Advanced Features (v2.0)
- **Blockchain Tracing**: Cryptocurrency transaction analysis
- **ML Duplicate Detection**: Semantic similarity-based deduplication
- **Scheduled Scans**: Automated continuous monitoring
- **Feature Management**: Role-based feature access

#### Caching Strategy

**Search Result Cache**
- TTL: 30 minutes (configurable)
- LRU eviction
- Query-based keys

**Scraped Content Cache**
- TTL: 2 hours (configurable)
- URL-based keys
- Content deduplication

**Entity Cache**
- TTL: 1 hour (configurable)
- Entity type-based organization

#### Connection Pooling

- HTTP connection reuse
- Configurable pool size
- Automatic connection management

#### Performance Monitoring

- Operation timing
- Success/error rates
- Resource usage tracking
- Performance dashboards

### 7. Export & Reporting

#### Export Formats

1. **PDF**
   - Professional briefing format
   - Color-coded sections
   - Source attribution
   - Executive summary

2. **JSON**
   - Machine-readable format
   - Complete data structure
   - API integration ready

3. **Markdown**
   - Documentation-friendly
   - Version control compatible
   - Easy to edit

4. **CSV**
   - Spreadsheet compatible
   - Entity lists
   - Statistical data

5. **XML**
   - Structured data format
   - Schema validation
   - Integration with XML tools

6. **HTML**
   - Web-viewable format
   - Styled presentation
   - Interactive elements

7. **Excel (XLSX)**
   - Advanced spreadsheet format
   - Multiple sheets
   - Charts and formatting

8. **YAML**
   - Configuration-friendly
   - Human-readable
   - Easy parsing

---

## Technical Specifications

### System Requirements

#### Minimum Requirements
- **OS**: Windows 10+, Linux (Ubuntu 18.04+), macOS 10.14+
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 2GB free space
- **Network**: Internet connection required

#### Recommended Requirements
- **OS**: Windows 11, Linux (Ubuntu 20.04+), macOS 11+
- **Python**: 3.10 or higher
- **RAM**: 16GB or more
- **Storage**: 10GB free space (for cache and logs)
- **Network**: Stable broadband connection

#### Optional Components
- **Redis**: For distributed task processing
- **Tor Browser**: For dark web access (or use embedded Tor)
- **Ollama**: For local LLM processing
- **Gemini API Key**: For cloud AI analysis

### Dependencies

#### Core Dependencies
```
flask==3.0.0
flask-cors==4.0.0
flask-socketio==5.3.5
redis==5.0.1
rq==1.15.1
requests==2.31.0
beautifulsoup4==4.12.2
lxml>=5.1.0
python-dotenv==1.0.0
```

#### AI Dependencies
```
google-generativeai==0.3.2
```

#### Export Dependencies
```
reportlab==4.0.7
openpyxl>=3.1.0
pyyaml>=6.0
```

#### ML Dependencies (Optional)
```
scikit-learn>=1.3.0
numpy>=1.24.0
```

#### Tor Support
```
pysocks==1.7.1
urllib3==2.1.0
```

### Configuration

#### Environment Variables

**Core Configuration**
```env
SECRET_KEY=your-secret-key-change-in-production
FLASK_DEBUG=0
FLASK_ENV=production
PORT=5000
```

**Redis Configuration**
```env
REDIS_URL=redis://localhost:6379/0
RQ_QUEUE_NAME=donna_searches
```

**AI Configuration**
```env
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-1.5-pro
OLLAMA_ENDPOINT=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
AI_PROVIDER_MODE=cloud
```

**Tor Configuration**
```env
TOR_ENABLED=1
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051
```

**Scraping Configuration**
```env
MAX_CONCURRENT_WORKERS=16
REQUEST_TIMEOUT_SECONDS=25
DEFAULT_DARK_WEB_LIMIT=25
DEFAULT_SURFACE_WEB_LIMIT=40
```

**Caching Configuration**
```env
ENABLE_CACHING=1
CACHE_TTL_SEARCH=1800
CACHE_TTL_SCRAPE=7200
MAX_CACHE_SIZE=1000
```

**Feature Flags**
```env
ENABLE_QUERY_EXPANSION=1
ENABLE_ENTITY_RELATIONSHIPS=1
ENABLE_PERFORMANCE_MONITORING=1
ENABLE_ML_RELEVANCE=1
ENABLE_THREAT_INTEL=1
ENABLE_COLLABORATION=1
```

**Threat Intelligence APIs (Optional)**
```env
VIRUSTOTAL_API_KEY=your-virustotal-key
ABUSEIPDB_API_KEY=your-abuseipdb-key
OTX_API_KEY=your-otx-key
SHODAN_API_KEY=your-shodan-key
CENSYS_API_KEY=your-censys-key
```

---

## User Guide

### Getting Started

#### Installation

**Windows (Automated)**
```cmd
cd "starter files"
start_windows.bat
# Database is automatically initialized
# Then manually start Flask: python app.py
```

**Linux/macOS (Manual)**
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

#### First Launch

1. **Access the Platform**
   - Open browser to `http://localhost:5000`
   - Login modal will appear automatically

2. **Login/Register**
   - **Default Admin**: `admin` / `admin123` (change immediately!)
   - Or register a new account
   - Session is automatically maintained

3. **Configure AI Provider**
   - Click on provider toggle (Cloud/Local)
   - For Cloud: Add Gemini API key in `.env`
   - For Local: Ensure Ollama is running

4. **Test Search**
   - Enter a test query (e.g., "data breach 2024")
   - Select search mode (Surface/Dark/Both)
   - Click "Start Intelligence Gathering"

### Basic Usage

#### Performing a Search

1. **Enter Query**
   - Type your search query in the search bar
   - Use specific terms for better results
   - Example: "ransomware payment addresses"

2. **Select Mode**
   - **Surface Web**: Fast, clearnet-only
   - **Dark Web**: Tor-enabled, .onion sources
   - **Both**: Comprehensive coverage (recommended)

3. **Choose AI Provider**
   - **Cloud LLM**: More powerful, requires API key
   - **Local LLM**: Privacy-focused, on-premise

4. **Execute Search**
   - Click "Start Intelligence Gathering"
   - Watch real-time progress updates
   - Results appear as they're discovered

5. **Review Results**
   - Executive summary
   - Dark web findings
   - Surface web findings
   - Extracted entities
   - Threat intelligence

6. **Export Report**
   - Click export button
   - Choose format (PDF, JSON, etc.)
   - Download report

### Advanced Features

#### Query Enhancement

Enable query expansion for better results:
- Automatic synonym generation
- Related term extraction
- Query optimization

#### Entity Relationships

View relationships between extracted entities:
- Entity graph visualization
- Relationship mapping
- Cluster analysis

#### Performance Monitoring

Access performance metrics:
- Operation timing
- Success rates
- Cache statistics
- Resource usage
- Real-time FPS tracking (`Ctrl+Shift+P`)
- Animation performance
- Auto-optimization settings

#### Copy/Paste Features

**Automatic Copy Buttons:**
- Hover over URLs, code blocks, or search results
- One-click copy with visual feedback
- Copy buttons appear automatically

**Clipboard History:**
- Last 50 copied items saved
- Access via `Ctrl/Cmd + K` then `Shift`
- Click any item to copy again
- Persists across sessions

**Right-Click Context Menu:**
- Copy, Copy as URL, Search this, Add to notes
- Appears on text selection

#### Quick Features

**Auto-Save:**
- Search drafts automatically saved
- Restores when you return

**Bookmarks:**
- Bookmark any search result
- Access via `Ctrl/Cmd + B`
- Persistent storage

**Quick Filters:**
- Filter buttons appear with results
- Filter by: All, Dark Web, Surface, Recent

**Drag and Drop:**
- Drop text to search
- Drop text files to search content

**Quick Templates:**
- Pre-defined search templates
- Custom templates support
- Quick access button (bottom-right)

**Quick Actions:**
- `Ctrl/Cmd + .` for quick action menu
- Shortcuts to common actions

#### Collaboration

**Create Shared Session**
1. Complete a search
2. Click "Share" button
3. Copy share token
4. Share with team members

**Join Shared Session**
1. Enter share token
2. View shared search
3. Add comments/annotations
4. See live updates

### Keyboard Shortcuts

**Search & Navigation:**
- `Ctrl/Cmd + K`: Focus search bar
- `Ctrl/Cmd + Enter`: Submit search
- `Ctrl/Cmd + Shift + V`: Paste and search
- `Double-Click`: Search selected text
- `Alt + 1-5`: Navigate between views

**Copy/Paste:**
- `Ctrl/Cmd + C`: Copy (with history tracking)
- `Ctrl/Cmd + Shift + C`: Copy current page URL
- `Ctrl/Cmd + K` then `Shift`: Clipboard history menu

**Quick Actions:**
- `Ctrl/Cmd + .`: Quick actions menu
- `Ctrl/Cmd + B`: Toggle bookmarks panel
- `Ctrl/Cmd + Shift + S`: Toggle select mode
- `Ctrl/Cmd + Shift + P`: Performance panel

**Reports:**
- `Ctrl/Cmd + E`: Export current report
- `Ctrl/Cmd + S`: Save/bookmark report
- `Ctrl/Cmd + R`: Rerun search

**Help:**
- `Ctrl/Cmd + /`: Show keyboard shortcuts
- `Escape`: Close modals/menus
- `Ctrl + Hover`: Preview link

---

## Developer Guide

### Project Structure

```
donna-ai/
├── app.py                    # Flask application entry point
├── requirements.txt          # Python dependencies
├── .env                      # Configuration (create this)
│
├── python_files/            # Core Python modules
│   ├── routes.py            # REST API endpoints
│   ├── tasks.py             # Background task functions
│   ├── search_orchestrator.py  # Search coordination
│   ├── scraper.py           # Web scraping engine
│   ├── ai_provider.py       # AI integration
│   ├── data_processor.py    # Entity extraction
│   ├── exporter.py          # Report export
│   ├── models.py            # SQLAlchemy data models
│   ├── database.py          # Database initialization
│   ├── auth.py              # Authentication system
│   ├── config.py            # Configuration
│   ├── blockchain_tracer.py # Blockchain tracing
│   ├── ml_duplicate_detector.py # ML duplicate detection
│   ├── scheduler.py         # Scheduled scans
│   ├── features.py          # Feature management
│   └── ...                  # Additional modules
│
├── static/                   # Frontend assets
│   ├── css/                 # Stylesheets
│   │   ├── styles.css      # Main styles
│   │   ├── animations.css  # Base animations
│   │   ├── enhanced-animations.css # Premium animations
│   │   └── custom-animations.css # Custom animations
│   ├── js/                  # JavaScript modules
│   │   ├── app.js          # Main application
│   │   ├── auth.js         # Authentication
│   │   ├── clipboard-utils.js # Copy/paste
│   │   ├── quick-features.js # Quick features
│   │   ├── ui-enhancements.js # UI enhancements
│   │   └── animation-performance.js # Performance monitoring
│   └── images/              # Images
│
├── templates/                # HTML templates
│   ├── index.html
│   └── errors/              # Error pages
│
└── starter files/           # Platform startup scripts
    ├── start_windows.bat   # Windows startup (auto DB init)
    ├── start_linux.sh      # Linux startup
    ├── start_mac.sh        # macOS startup
    └── ...
```

### Adding New Features

#### Adding a New Search Engine

1. Edit `python_files/scraper.py`
2. Add engine URL to appropriate list:
   ```python
   DARK_WEB_ENGINES.append("http://new-engine.onion/search?q={query}")
   ```
3. Test search functionality

#### Adding a New Entity Type

1. Edit `python_files/data_processor.py`
2. Add extraction pattern:
   ```python
   def extract_custom_entity(text: str) -> List[str]:
       pattern = r'your-regex-pattern'
       return re.findall(pattern, text)
   ```
3. Update entity aggregation
4. Update frontend display in `report-renderer.js`

#### Adding a New Export Format

1. Edit `python_files/exporter.py`
2. Add export function:
   ```python
   def export_custom(report: Dict[str, Any]) -> io.BytesIO:
       # Your implementation
       pass
   ```
3. Update routes.py to handle new format
4. Update frontend export menu

### Testing

#### Running Tests
```bash
pytest
```

#### With Coverage
```bash
pytest --cov=. --cov-report=html
```

### Code Style

- Follow PEP 8 for Python code
- Use type hints where possible
- Document functions with docstrings
- Keep functions focused and small
- Use meaningful variable names

---

## API Reference

See `ENDPOINTS.md` for complete API documentation.

### Quick Reference

**Search Endpoints**
- `POST /api/search` - Initiate search
- `GET /api/search/<id>/status` - Get status
- `GET /api/search/history` - Get history

**Export Endpoints**
- `POST /api/export` - Export report

**Provider Endpoints**
- `GET /api/providers` - Get provider config
- `POST /api/providers/select` - Select provider

**Performance Endpoints**
- `GET /api/performance/metrics` - Get metrics
- `POST /api/cache/clear` - Clear cache

**Collaboration Endpoints**
- `GET /api/collaboration/session/<id>` - Get session
- `POST /api/collaboration/share` - Share session

**Authentication Endpoints (v2.0)**
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `POST /api/auth/logout` - User logout
- `GET /api/auth/me` - Get current user info

**New Feature Endpoints (v2.0)**
- `POST /api/blockchain/trace` - Trace cryptocurrency address
- `GET /api/scheduled-scans` - List scheduled scans
- `POST /api/scheduled-scans` - Create scheduled scan
- `GET /api/system/stats` - Get system statistics
- `GET /api/features/status` - Get feature status

**AI Actions**
- `POST /api/ai-action` - Perform AI action

---

## Deployment Guide

### Production Checklist

- [ ] Set `FLASK_DEBUG=0`
- [ ] Generate strong `SECRET_KEY`
- [ ] Set `SESSION_COOKIE_SECURE=1` (for HTTPS)
- [ ] Configure production `REDIS_URL`
- [ ] Set up reverse proxy (nginx/Apache)
- [ ] Enable SSL/TLS
- [ ] Configure logging
- [ ] Set up monitoring
- [ ] Review API keys and secrets
- [ ] Test all endpoints
- [ ] Verify WebSocket connections
- [ ] Test export functionality

### Docker Deployment (Future)

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

### Kubernetes Deployment (Future)

See roadmap for Kubernetes helm charts.

---

## Troubleshooting

### Common Issues

#### Search Stuck at "Queued"
- Check if worker is running
- Verify Redis connection
- Check worker logs

#### No Results Found
- Try different search terms
- Check internet connection
- Verify Tor is working (for dark web)

#### AI Report Generation Failed
- Check API key (for cloud mode)
- Verify Ollama is running (for local mode)
- System will fallback automatically

#### Tor Connection Failed
- Install Tor Browser
- Check Tor ports (9050, 9051)
- Verify TOR_ENABLED=1 in .env

### Diagnostic Commands

**Check Redis**
```bash
redis-cli ping
```

**Check Tor**
```bash
netstat -an | grep 9050
```

**Health Check**
```bash
curl http://localhost:5000/diag/health
```

---

## Security & Privacy

### Security Measures

- Input validation on all endpoints
- XSS prevention (HTML escaping)
- SQL injection prevention
- CSRF protection
- Security headers (CSP, HSTS, etc.)
- Rate limiting ready

### Privacy Features

- Local LLM option (no data sent to cloud)
- Tor integration for anonymous access
- No telemetry or tracking
- Local-only search history
- Optional collaboration features

### Legal Considerations

⚠️ **IMPORTANT**: Use only for lawful purposes.

**Acceptable Use:**
- Cybersecurity research
- Threat intelligence
- Investigative journalism
- Academic research
- Law enforcement (with proper authority)

**Prohibited Use:**
- Illegal hacking
- Harassment or stalking
- Copyright infringement
- Fraud or identity theft
- Any illegal activity

---

## Appendix

### A. Glossary

- **OSINT**: Open Source Intelligence
- **IOC**: Indicator of Compromise
- **Tor**: The Onion Router
- **LLM**: Large Language Model
- **TF-IDF**: Term Frequency-Inverse Document Frequency
- **LRU**: Least Recently Used (cache eviction)
- **TTL**: Time To Live

### B. Acronyms

- **API**: Application Programming Interface
- **REST**: Representational State Transfer
- **WebSocket**: Full-duplex communication protocol
- **JSON**: JavaScript Object Notation
- **CSV**: Comma-Separated Values
- **PDF**: Portable Document Format
- **XLSX**: Excel Spreadsheet Format
- **YAML**: YAML Ain't Markup Language

### C. References

- Flask Documentation: https://flask.palletsprojects.com/
- Tor Project: https://www.torproject.org/
- Google Gemini API: https://ai.google.dev/
- Ollama: https://ollama.ai/
- VirusTotal API: https://developers.virustotal.com/
- AbuseIPDB API: https://www.abuseipdb.com/api

### D. Support

- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Documentation**: This manual and README.md

### E. Version History

- **v1.0.0** (Current): Initial release with full feature set

---

**Document End**

*This manual is maintained as part of the DONNA AI project. For updates and corrections, please refer to the project repository.*

