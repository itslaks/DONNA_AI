# DONNA AI – OSINT Intelligence Platform

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform: Windows | Linux | macOS](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

Modern **dark web + surface web** intelligence gathering platform with real-time search orchestration, WebSocket status streaming, and AI-powered professional report generation. Designed for OSINT researchers, security analysts, and intelligence professionals.

---

## 🎯 Key Features

### **Comprehensive Search Coverage**
- 🌐 **Surface Web Search**: Meta-search across DuckDuckGo and other clearnet engines
- 🧅 **Dark Web Search**: Tor-enabled searches across .onion domains and dark web search engines
- 🔄 **Dual Mode**: Search both simultaneously for complete intelligence coverage
- 🔎 **Query Enhancement**: Automatic query expansion and optimization for better results

### **AI-Powered Intelligence Reports**
- 🤖 **Multi-Provider AI Support**:
  - **Cloud LLM (Gemini)**: Primary AI provider for advanced analysis
  - **Local LLM (Ollama)**: Privacy-focused local processing with automatic fallback
  - **Offline Mode**: Deterministic report generation when AI is unavailable
- 📊 **Professional Reports**: Structured intelligence reports with executive summaries, findings, confidence scores, and source indexing
- 🎨 **Multiple Export Formats**: PDF, Markdown, JSON, CSV, XML, HTML, Excel (XLSX), and YAML exports
- 📈 **Advanced Report Generation**: Enhanced report templates with entity relationships and threat intelligence

### **Real-Time Processing**
- ⚡ **WebSocket Streaming**: Live progress updates during search execution
- 🔄 **Background Jobs**: Non-blocking search processing using threading (Windows-compatible)
- 📈 **Progress Tracking**: Phase-by-phase status updates (Initializing → Searching → Scraping → Processing → AI Analysis)
- 🔧 **Optional RQ Support**: Redis Queue worker available for distributed processing
- 📊 **Performance Monitoring**: Real-time metrics, timing analysis, and performance dashboards

### **Advanced Capabilities**
- 🛡️ **Tor Integration**: Automatic Tor circuit management with embedded Tor support
- 🔍 **Entity Extraction**: Automated extraction of emails, IPs, domains, hashes, and other IOCs
- 🧩 **Pattern Analysis**: Confidence scoring and relationship mapping
- 🔐 **Security-First**: Rate limiting, request sanitization, and anti-detection measures
- 🚨 **Threat Intelligence**: Integration with VirusTotal, AbuseIPDB, OTX, and other TI sources
- 🤖 **ML-Powered Relevance**: TF-IDF and cosine similarity for intelligent result ranking
- 💾 **Advanced Caching**: LRU cache with TTL for improved performance
- 👥 **Real-Time Collaboration**: Shared search sessions, comments, annotations, and live presence
- 🔗 **Entity Relationships**: Automatic mapping of relationships between extracted entities
- 💰 **Blockchain Tracing**: Cryptocurrency transaction analysis (Bitcoin, Ethereum)
- 🔄 **ML Duplicate Detection**: Semantic similarity-based deduplication
- ⏰ **Scheduled Scans**: Automated continuous monitoring with alerts
- 🗄️ **Database Persistence**: PostgreSQL/SQLite support with SQLAlchemy ORM
- 🔐 **Authentication System**: Flask-Login with role-based access control
- 📊 **Performance Monitoring**: Real-time FPS tracking and auto-optimization

### **Enhanced UI/UX Features**
- 🎨 **Premium Animations**: 40+ custom animation types with GPU acceleration
- 📋 **Copy/Paste Functionality**: Comprehensive clipboard management with history
- ⚡ **Quick Features**: Auto-save, bookmarks, templates, drag-and-drop
- 🎯 **Interactive Effects**: 3D tilt, magnetic hover, ripple effects, particle backgrounds
- 📈 **Performance Monitoring**: Automatic optimization based on device capabilities
- ⌨️ **Keyboard Shortcuts**: Extensive keyboard navigation and quick actions
- 🎭 **Visual Enhancements**: Smooth transitions, glow effects, scroll animations

---

## 🏗️ Architecture Overview

```
┌─────────────────┐
│   Flask App     │ ← Socket.IO, REST API
│   (app.py)      │
└────────┬────────┘
         │
    ┌────┴─────────────────────────┐
    │                               │
┌───▼────────┐            ┌────────▼─────┐
│   Redis    │            │ Background    │
│   Queue    │◄──────────►│ Tasks (thread)│
│ (optional) │            │ (tasks.py)    │
└────────────┘            └────────┬──────┘
                                   │
                          ┌────────▼──────────┐
                          │ Search Orchestrator│
                          │(search_orchestr.)  │
                          └────────┬───────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
      ┌─────▼──────┐      ┌───────▼────────┐    ┌───────▼──────┐
      │   Scraper   │      │  Tor Manager   │    │ AI Provider  │
      │(scraper.py) │      │(tor_manager.py)│    │(ai_provider.)│
      └─────────────┘      └────────────────┘    └──────────────┘
            │                      │                      │
      ┌─────▼──────────────────────▼──────────────────────▼─────┐
      │            Data Processor & Entity Extraction            │
      │                   (data_processor.py)                    │
      └──────────────────────────────────────────────────────────┘
```

### **Core Components**

| Component | Purpose |
|-----------|---------|
| `app.py` | Flask application factory, Socket.IO integration, session management, collaboration handlers |
| `python_files/routes.py` | REST API endpoints for search, status, history, exports, performance, cache |
| `python_files/worker.py` | RQ worker process for background job execution (optional) |
| `python_files/tasks.py` | Background task functions using threading (Windows-compatible) |
| `python_files/search_orchestrator.py` | Main search coordination and workflow management |
| `python_files/scraper.py` | Web scraping engine with anti-detection and concurrent fetching |
| `python_files/advanced_scraper.py` | Enhanced scraping with advanced anti-detection and retry logic |
| `python_files/tor_manager.py` | Tor circuit management, health monitoring, embedded Tor support |
| `python_files/ai_provider.py` | Multi-provider AI integration (Gemini, Ollama, fallback) |
| `python_files/advanced_report_generator.py` | Enhanced report generation with entity relationships |
| `python_files/data_processor.py` | Entity extraction, pattern analysis, confidence scoring |
| `python_files/exporter.py` | Report export in 8 formats: PDF, Markdown, JSON, CSV, XML, HTML, Excel, YAML |
| `python_files/models.py` | Data models and in-memory storage layer |
| `python_files/config.py` | Centralized configuration management |
| `python_files/utils.py` | Utility functions and helpers |
| `python_files/validators.py` | Input validation and sanitization |
| `python_files/middleware.py` | Request/response middleware and security headers |
| `python_files/cache_manager.py` | LRU cache with TTL for search results and scraped content |
| `python_files/performance_monitor.py` | Performance metrics collection and analysis |
| `python_files/collaboration.py` | Real-time collaboration features (sessions, comments, annotations) |
| `python_files/threat_intelligence.py` | Threat intelligence integration (VirusTotal, AbuseIPDB, OTX) |
| `python_files/ml_relevance.py` | ML-based relevance scoring using TF-IDF and cosine similarity |
| `python_files/query_enhancer.py` | Query expansion and optimization |
| `python_files/entity_relationships.py` | Entity relationship mapping and graph construction |
| `python_files/connection_pool.py` | HTTP connection pooling for improved performance |

---

## 🚀 Quick Start

### **Prerequisites**

- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **Redis Server** ([Windows](https://github.com/microsoftarchive/redis/releases) | [Linux/macOS](https://redis.io/download))
- **Tor Browser** (optional, for dark web searches) ([Download](https://www.torproject.org/download/))
- **Gemini API Key** (optional, for cloud AI) ([Get Key](https://makersuite.google.com/app/apikey))

---

## 📦 Installation & Setup

### **🪟 Option A: Automated Setup (Windows/Linux/macOS)**

DONNA AI includes platform-specific startup scripts that automate background services.

#### **🎬 Quick Start**

**Windows:**
```cmd
cd "starter files"
start_windows.bat
# Then manually start Flask: python app.py
```

**Linux:**
```bash
cd "starter files"
chmod +x start_linux.sh stop_linux.sh
./start_linux.sh
# Then manually start Flask: python app.py
```

**macOS:**
```bash
cd "starter files"
chmod +x start_mac.sh stop_mac.sh
./start_mac.sh
# Then manually start Flask: python app.py
```

The startup scripts will automatically:
- ✅ Activate virtual environment (if exists)
- ✅ Start Redis server (if available)
- ✅ Start Tor service (if available)
- ✅ Launch RQ worker in background (if available)
- ⚠️ **Flask application must be started manually**: `python app.py`

**Access the platform:** After starting Flask, open `http://localhost:5000` in your browser

---

#### **📜 Available Executable Scripts**

All scripts are located in the `starter files/` directory.

| Platform | Script | Description |
|----------|--------|-------------|
| **Windows** | `start_windows.bat` | Starts background services (Redis, Tor, Worker) |
| **Windows** | `stop_windows.bat` | Stops all background services |
| **Linux** | `start_linux.sh` | Starts background services (Redis, Tor, Worker) |
| **Linux** | `stop_linux.sh` | Stops all background services |
| **macOS** | `start_mac.sh` | Starts background services (Redis, Tor, Worker) |
| **macOS** | `stop_mac.sh` | Stops all background services |

**Note:** Flask application (`python app.py`) must be started manually in a separate terminal.

---

#### **🔧 Detailed Setup Steps**

##### **Windows Setup**

**Step 1: Start Background Services**
```cmd
cd "starter files"
start_windows.bat
```

**What it does:**
1. **🐍 Virtual Environment** - Activates if exists
2. **📦 Redis Server** - Starts on port 6379 (if available)
3. **🧅 Tor Service** - Starts on ports 9050/9051 (if available)
4. **⚙️ RQ Worker** - Launches in background (if available)

**Step 2: Start Flask Application (Manual)**
```cmd
# From project root
python app.py
```

Or with virtual environment:
```cmd
call venv\Scripts\activate.bat && python app.py
```

**Step 3: Stop Services (when done)**
```cmd
cd "starter files"
stop_windows.bat
```

**Note:** Flask must be stopped manually (Ctrl+C in terminal)

---

##### **Linux Setup**

**Step 1: Make Scripts Executable**
```bash
cd "starter files"
chmod +x start_linux.sh stop_linux.sh
```

**Step 2: Start Background Services**
```bash
./start_linux.sh
```

**Step 3: Start Flask Application (Manual)**
```bash
# From project root
python app.py
```

Or with virtual environment:
```bash
source venv/bin/activate && python app.py
```

**Step 4: Stop Services (when done)**
```bash
./stop_linux.sh
```

**Note:** Flask must be stopped manually (Ctrl+C in terminal)

---

##### **macOS Setup**

**Step 1: Make Scripts Executable**
```bash
cd "starter files"
chmod +x start_mac.sh stop_mac.sh
```

**Step 2: Start Background Services**
```bash
./start_mac.sh
```

**Step 3: Start Flask Application (Manual)**
```bash
# From project root
python app.py
```

Or with virtual environment:
```bash
source venv/bin/activate && python app.py
```

**Step 4: Stop Services (when done)**
```bash
./stop_mac.sh
```

**Note:** Flask must be stopped manually (Ctrl+C in terminal)

---

#### **🛠️ Windows Troubleshooting**

##### **Issue: "Redis not found"**

**Solution 1: Download Redis for Windows**
```cmd
# Download from:
https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.msi

# Install to: C:\Program Files\Redis
# Then run: start_windows.bat
```

**Solution 2: Use WSL (Windows Subsystem for Linux)**
```cmd
# In WSL terminal:
sudo apt update
sudo apt install redis-server
redis-server

# Keep WSL terminal open and run start_windows.bat in Windows
```

**Solution 3: Use Docker**
```cmd
docker run -d -p 6379:6379 redis
# Then run: cd "starter files" && start_windows.bat
```

**Linux/macOS:**
```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# RHEL/CentOS
sudo yum install redis

# macOS
brew install redis
```

---

##### **Issue: "Tor not found"**

**Solution 1: Install Tor Browser (Easiest)**
```
1. Download from: https://www.torproject.org/download/
2. Install to default location
3. Close Tor Browser (don't need it running)
4. Run: cd "starter files" && start_windows.bat (or start_linux.sh/start_mac.sh)
```

**Solution 2: Use Embedded Tor**
```
DONNA AI will automatically attempt to start embedded Tor.
Just ensure TOR_ENABLED=1 in .env file.
```

**Solution 3: Install Tor Service (Linux/macOS)**
```bash
# Linux
sudo apt-get install tor

# macOS
brew install tor
```

**Solution 4: Dark web searches will be skipped**
```
Surface web searches will still work fine.
```

---

##### **Issue: Worker Not Processing**

**Symptoms:** Search stuck at "queued"

**Diagnostic Steps:**
```cmd
# Windows: Check worker logs
type logs\worker.log

# Linux/macOS: Check worker logs
tail -f logs/worker.log

# Check Redis connection
redis-cli ping
# Should return: PONG

# Restart services
# Windows: stop_windows.bat then start_windows.bat
# Linux: ./stop_linux.sh then ./start_linux.sh
# macOS: ./stop_mac.sh then ./start_mac.sh
```

---

##### **Issue: Port Already in Use**

**Error:** `Port 5000 is already in use`

**Solution:**
```cmd
# Windows: Find process using port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux: Find process using port 5000
lsof -i :5000
kill -9 <PID>

# macOS: Find process using port 5000
lsof -i :5000
kill -9 <PID>

# Or change port in .env
PORT=5001
```

---

### **🐧 Option B: Manual Setup (Linux/macOS/Windows)**

#### **1. Clone Repository**

```bash
git clone https://github.com/itslaks/DONNA_AI.git
cd donna-ai
```

#### **2. Create Virtual Environment**

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Linux/macOS:
source venv/bin/activate

# Windows (PowerShell):
venv\Scripts\Activate.ps1

# Windows (CMD):
venv\Scripts\activate.bat
```

#### **3. Install Dependencies**

```bash
pip install -r requirements.txt
```

#### **4. Configure Environment**

Create a `.env` file in the project root:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-change-in-production
FLASK_DEBUG=1
FLASK_ENV=development

# Redis
REDIS_URL=redis://localhost:6379/0
RQ_QUEUE_NAME=donna_searches

# AI Provider - Gemini (Cloud)
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-1.5-pro

# AI Provider - Ollama (Local)
OLLAMA_ENDPOINT=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b

# AI Mode: 'cloud' or 'local'
AI_PROVIDER_MODE=cloud

# Tor Configuration
TOR_ENABLED=1
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051

# Scraping
MAX_CONCURRENT_WORKERS=16
REQUEST_TIMEOUT_SECONDS=25
DEFAULT_DARK_WEB_LIMIT=25
DEFAULT_SURFACE_WEB_LIMIT=40

# Caching
ENABLE_CACHING=1
CACHE_TTL_SEARCH=1800
CACHE_TTL_SCRAPE=7200
MAX_CACHE_SIZE=1000

# Advanced Features
ENABLE_QUERY_EXPANSION=1
ENABLE_ENTITY_RELATIONSHIPS=1
ENABLE_PERFORMANCE_MONITORING=1
ENABLE_ML_RELEVANCE=1
ENABLE_THREAT_INTEL=1
ENABLE_COLLABORATION=1

# Threat Intelligence APIs (optional)
VIRUSTOTAL_API_KEY=your-virustotal-api-key
ABUSEIPDB_API_KEY=your-abuseipdb-api-key
OTX_API_KEY=your-otx-api-key
SHODAN_API_KEY=your-shodan-api-key
CENSYS_API_KEY=your-censys-api-key

# Machine Learning
ML_MODEL_PATH=models/relevance_model.pkl
```

#### **5. Start Redis Server**

```bash
# Linux/macOS
redis-server

# Or as service
sudo systemctl start redis

# macOS with Homebrew
brew services start redis

# Windows - see Windows setup above
```

#### **6. Start Tor (Optional, for Dark Web)**

```bash
# Linux
sudo systemctl start tor

# macOS with Homebrew
brew services start tor

# Or launch Tor Browser

# Windows - see Windows setup above
```

#### **7. Initialize Database**

**Note**: Database initialization is now automatic when using startup scripts!

For manual initialization:
```bash
python python_files/init_db.py
```

This will:
- Create all database tables
- Create default admin user (username: `admin`, password: `admin123`)

#### **8. Start Background Services**

**Windows:**
```cmd
cd "starter files"
start_windows.bat
```

**Linux:**
```bash
cd "starter files"
chmod +x start_linux.sh
./start_linux.sh
```

**macOS:**
```bash
cd "starter files"
chmod +x start_mac.sh
./start_mac.sh
```

This will start:
- Redis server (if available)
- Tor service (if available)
- Database initialization (automatic)
- RQ worker in background (if available)

#### **9. Start Flask Application (Manual)**

```bash
# In a terminal (with venv activated if using one)
python app.py
```

**Note:** Flask must be started manually. The startup scripts only start background services.

#### **10. Access the Platform**

Open your browser to: **http://localhost:5000**

**First Time Setup:**
- Login with default admin: `admin` / `admin123`
- **IMPORTANT**: Change the default password immediately!

#### **11. Stop Services (When Done)**

**Windows:**
```cmd
cd "starter files"
stop_windows.bat
# Then stop Flask: Press Ctrl+C in Flask terminal
```

**Linux:**
```bash
cd "starter files"
./stop_linux.sh
# Then stop Flask: Press Ctrl+C in Flask terminal
```

**macOS:**
```bash
cd "starter files"
./stop_mac.sh
# Then stop Flask: Press Ctrl+C in Flask terminal
```

---

## 🎮 Usage Guide

### **Basic Search Workflow**

1. **Enter Search Query**
   - Example: `"data breach 2024"`, `"ransomware leak"`, `"exposed credentials"`

2. **Select Search Mode**
   - 🌐 **Surface Web Only**: Fast, clearnet-only searches
   - 🧅 **Dark Web Only**: Tor-enabled .onion searches
   - 🔄 **Both**: Comprehensive coverage (recommended)

3. **Choose AI Provider** (Optional)
   - ☁️ **Cloud LLM**: Advanced Gemini AI analysis
   - 💻 **Local LLM**: Privacy-focused Ollama processing

4. **Execute Search**
   - Real-time progress updates appear
   - Results stream as they're discovered

5. **Review Intelligence Report**
   - Executive summary
   - Dark web findings with evidence
   - Surface web findings with sources
   - Extracted entities (emails, IPs, domains, hashes)
   - Pattern analysis and timeline
   - Confidence scoring
   - Complete source index

6. **Export Report**
   - 📄 **PDF**: Professional briefing format
   - 📝 **Markdown**: Documentation-ready
   - 📊 **JSON**: Machine-readable
   - 📈 **CSV**: Spreadsheet-compatible
   - 📋 **XML**: Structured data format
   - 🌐 **HTML**: Web-viewable format
   - 📑 **Excel (XLSX)**: Advanced spreadsheet format
   - ⚙️ **YAML**: Configuration-friendly format

---

### **🖥️ Daily Usage**

#### **Starting Your Workday**

**Windows:**
```cmd
cd "starter files"
start_windows.bat
# Then in another terminal: python app.py
```

**Linux:**
```bash
cd "starter files"
./start_linux.sh
# Then in another terminal: python app.py
```

**macOS:**
```bash
cd "starter files"
./start_mac.sh
# Then in another terminal: python app.py
```

**What happens:**
1. ✅ Activates virtual environment (if exists)
2. ✅ Starts Redis (if available)
3. ✅ Starts Tor (if available)
4. ✅ Launches RQ worker in background (if available)
5. ⚠️ **Flask must be started manually**: `python app.py`

#### **Using the Platform**

1. Open browser to `http://localhost:5000`
2. Enter your OSINT query
3. Select search scope (both/dark/surface)
4. Watch real-time progress
5. Review and export reports

#### **Ending Your Workday**

**Windows:**
```cmd
cd "starter files"
stop_windows.bat
# Then stop Flask: Press Ctrl+C in Flask terminal
```

**Linux:**
```bash
cd "starter files"
./stop_linux.sh
# Then stop Flask: Press Ctrl+C in Flask terminal
```

**macOS:**
```bash
cd "starter files"
./stop_mac.sh
# Then stop Flask: Press Ctrl+C in Flask terminal
```

---

### **🔍 Example Search Scenarios**

#### **Scenario 1: Data Breach Investigation**

```
Query: "megacorp data breach 2024"
Mode: Both (Surface + Dark Web)
AI: Cloud LLM (Gemini)

Expected Results:
- News articles about the breach
- Dark web forum discussions
- Potential data dumps or listings
- Extracted email domains and IPs
- Timeline of breach disclosure
```

#### **Scenario 2: Ransomware Research**

```
Query: "LockBit ransomware samples"
Mode: Dark Web Only
AI: Local LLM (for privacy)

Expected Results:
- Dark web marketplace listings
- Ransomware-as-a-service ads
- Victim lists and demands
- Payment wallets and amounts
- Technical indicators (hashes, C2 servers)
```

#### **Scenario 3: Threat Actor Profiling**

```
Query: "APT28 recent campaigns"
Mode: Surface Web Only
AI: Cloud LLM

Expected Results:
- Security vendor reports
- Government advisories
- TTPs and IOCs
- Attribution evidence
- Campaign timelines
```

---

## 🔧 Configuration

### **Environment Variables**

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key (change in production!) | `dev-secret-key-change-me` |
| `FLASK_DEBUG` | Enable debug mode | `1` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `RQ_QUEUE_NAME` | Redis queue name | `donna_searches` |
| **AI - Gemini** | | |
| `GEMINI_API_KEY` | Google Gemini API key | (required for cloud AI) |
| `GEMINI_MODEL` | Gemini model name | `gemini-1.5-pro` |
| **AI - Ollama** | | |
| `OLLAMA_ENDPOINT` | Ollama API endpoint | `http://localhost:11434` |
| `OLLAMA_MODEL` | Ollama model name | `llama3.2:3b` |
| `AI_PROVIDER_MODE` | Default provider: `cloud` or `local` | `cloud` |
| **Tor** | | |
| `TOR_ENABLED` | Enable Tor integration | `1` |
| `TOR_SOCKS_PORT` | Tor SOCKS proxy port | `9050` |
| `TOR_CONTROL_PORT` | Tor control port | `9051` |
| **Scraping** | | |
| `MAX_CONCURRENT_WORKERS` | Concurrent scraping threads | `8` |
| `REQUEST_TIMEOUT_SECONDS` | HTTP request timeout | `30` |
| `DEFAULT_DARK_WEB_LIMIT` | Max dark web results | `25` |
| `DEFAULT_SURFACE_WEB_LIMIT` | Max surface web results | `40` |
| **Caching** | | |
| `ENABLE_CACHING` | Enable caching layer | `1` |
| `CACHE_TTL_SEARCH` | Search cache TTL (seconds) | `1800` |
| `CACHE_TTL_SCRAPE` | Scrape cache TTL (seconds) | `7200` |
| `MAX_CACHE_SIZE` | Maximum cache size | `1000` |
| **Advanced Features** | | |
| `ENABLE_QUERY_EXPANSION` | Enable query enhancement | `1` |
| `ENABLE_ENTITY_RELATIONSHIPS` | Enable entity relationship mapping | `1` |
| `ENABLE_PERFORMANCE_MONITORING` | Enable performance tracking | `1` |
| `ENABLE_ML_RELEVANCE` | Enable ML-based relevance scoring | `1` |
| `ENABLE_THREAT_INTEL` | Enable threat intelligence | `1` |
| `ENABLE_COLLABORATION` | Enable real-time collaboration | `1` |
| **Threat Intelligence APIs** | | |
| `VIRUSTOTAL_API_KEY` | VirusTotal API key (optional) | (none) |
| `ABUSEIPDB_API_KEY` | AbuseIPDB API key (optional) | (none) |
| `OTX_API_KEY` | OTX API key (optional) | (none) |
| `SHODAN_API_KEY` | Shodan API key (optional) | (none) |
| `CENSYS_API_KEY` | Censys API key (optional) | (none) |
| **Machine Learning** | | |
| `ML_MODEL_PATH` | Path to ML relevance model | `models/relevance_model.pkl` |

---

## 📊 API Reference

### **Search Endpoints**

#### **POST `/api/search`**
Initiate a new search job.

**Request:**
```json
{
  "query": "data breach 2024",
  "mode": "both",
  "advanced": {
    "provider_mode": "cloud",
    "dark_limit": 25,
    "surface_limit": 40,
    "max_workers": 8
  }
}
```

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "search_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "queued"
}
```

#### **GET `/api/search/{search_id}/status`**
Get search status and results.

**Response:**
```json
{
  "search_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "query": "data breach 2024",
  "mode": "both",
  "created_at": "2025-12-20T10:30:00Z",
  "result": {
    "report": { ... },
    "statistics": { ... },
    "entities": { ... }
  }
}
```

#### **GET `/api/search/history`**
Get recent search history.

**Response:**
```json
{
  "items": [
    {
      "id": "550e8400-...",
      "query": "data breach 2024",
      "mode": "both",
      "status": "completed",
      "created_at": "2025-12-20T10:30:00Z"
    }
  ],
  "total": 1
}
```

### **Provider Endpoints**

#### **GET `/api/providers`**
Get current AI provider configuration.

**Response:**
```json
{
  "active_mode": "cloud",
  "available_modes": ["cloud", "local"],
  "gemini_configured": true,
  "ollama_configured": true
}
```

#### **POST `/api/providers/select`**
Change active AI provider.

**Request:**
```json
{
  "provider_mode": "local"
}
```

### **Performance & Cache Endpoints**

#### **GET `/api/performance/metrics`**
Get performance metrics and statistics.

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

#### **POST `/api/cache/clear`**
Clear all caches.

**Response:**
```json
{
  "success": true,
  "message": "All caches cleared"
}
```

### **Export Endpoints**

#### **POST `/api/export`**
Export report in various formats.

**Request:**
```json
{
  "format": "pdf",
  "report": { ... }
}
```

**Response:** Binary file download

---

## 🔌 WebSocket Events

### **Client → Server**

- `connect`: Initial connection
- `join_search_room`: Join search-specific room
  ```javascript
  socket.emit('join_search_room', { search_id: 'xxx' });
  ```
- `leave_search_room`: Leave search room
- `create_shared_session`: Create a shared search session for collaboration
  ```javascript
  socket.emit('create_shared_session', { search_id: 'xxx', query: '...' });
  ```
- `join_shared_session`: Join an existing shared session
- `add_comment`: Add a comment to a search result
- `add_annotation`: Add an annotation to a search result
- `update_presence`: Update user presence in a session
- `get_comments`: Get comments for a search or result

### **Server → Client**

- `connection_ack`: Connection confirmation
- `search_progress`: Real-time search updates
  ```javascript
  {
    search_id: 'xxx',
    phase: 'scraping',
    progress: 45,
    message: 'Scraping complete',
    scraped_sources: 23,
    performance_metrics: {...}
  }
  ```
- `shared_session_created`: Shared session created
- `joined_shared_session`: Successfully joined a shared session
- `user_joined_session`: Another user joined the session
- `comment_added`: New comment added to a result
- `annotation_added`: New annotation added to a result
- `presence_updated`: User presence updated
- `comments`: Comments for a search or result

---

## 🧪 Testing

### **Run All Tests**

```bash
pytest
```

### **Run with Coverage**

```bash
pytest --cov=. --cov-report=html
```

### **Run Specific Test File**

```bash
pytest tests/test_data_processor.py -v
```

---

## 🛠️ Troubleshooting

### **Windows-Specific Issues**

#### **Issue: Batch script won't run**

**Error:** "Windows cannot find the batch file"

**Solution:**
```cmd
# Run from the correct directory
cd C:\path\to\donna-ai\starter files

# Or use full path
C:\path\to\donna-ai\starter files\start_windows.bat
```

---

#### **Issue: Virtual environment activation fails**

**Error:** "cannot be loaded because running scripts is disabled"

**Solution:**
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again
cd "starter files"
start_windows.bat
```

---

#### **Issue: Redis not installing**

**Solutions:**

**Option 1: Use MSI Installer**
```
Download: https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.msi
Install to: C:\Program Files\Redis
```

**Option 2: Use Chocolatey**
```powershell
choco install redis-64
```

**Option 3: Use Docker**
```cmd
docker run -d -p 6379:6379 --name redis redis
```

---

### **General Issues**

#### **Issue: Redis Connection Failed**

**Symptoms:** Worker won't start, "Redis connection failed" error

**Solutions:**
1. Ensure Redis is running: `redis-cli ping` (should return `PONG`)
2. Check Redis URL in `.env` matches your Redis configuration
3. On Windows, verify Redis is in PATH or use full path in batch script

---

#### **Issue: Tor Circuit Unavailable**

**Symptoms:** Dark web searches fail, "Could not establish Tor circuit"

**Solutions:**
1. **Option A**: Start Tor Browser (easiest)
2. **Option B**: Install Tor service: `sudo apt install tor` (Linux)
3. **Option C**: DONNA AI will try embedded Tor automatically
4. Check Tor is listening: `netstat -an | grep 9050` (Linux) or `netstat -an | findstr 9050` (Windows)

---

#### **Issue: Worker Not Processing Jobs**

**Symptoms:** Search stuck at "queued", no progress updates

**Solutions:**
1. Check worker is running: Check logs in `logs/worker.log`
2. Verify Redis connection: Worker logs should show "Connected to Redis"
3. Check for errors in worker logs
4. Restart services: 
   - Windows: `cd "starter files" && stop_windows.bat && start_windows.bat`
   - Linux: `cd "starter files" && ./stop_linux.sh && ./start_linux.sh`
   - macOS: `cd "starter files" && ./stop_mac.sh && ./start_mac.sh`
   - Note: The system uses threading by default, so RQ worker is optional

---

#### **Issue: AI Generation Failed**

**Symptoms:** Report shows "automated analysis" or missing AI sections

**Solutions:**
1. **Cloud Mode**: Check `GEMINI_API_KEY` is set correctly in `.env`
2. **Local Mode**: Ensure Ollama is running: `ollama list`
3. Check API quotas/rate limits
4. System automatically falls back to deterministic reports if AI unavailable

---

#### **Issue: Scraping Returns No Results**

**Symptoms:** Search completes but finds 0 results

**Solutions:**
1. Try a different search query (more specific terms often work better)
2. Check internet connection
3. Some sites may be blocking requests - try different search terms
4. For dark web: Ensure Tor is working properly

---

## 🔒 Security Considerations

### **Production Deployment**

1. **Change Secret Key**: Generate a strong random key
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **Enable HTTPS**: Use a reverse proxy (nginx/Apache) with SSL
3. **Set Secure Cookies**: 
   ```env
   SESSION_COOKIE_SECURE=1
   SESSION_COOKIE_SAMESITE=Strict
   ```

4. **Rate Limiting**: Implement rate limiting on API endpoints
5. **Input Validation**: Already implemented, but review for your use case
6. **API Key Security**: Never commit `.env` to version control

### **Privacy**

- Tor usage provides anonymity for dark web searches
- Local LLM mode (Ollama) keeps data on-premise
- No telemetry or external logging by default
- Search history stored locally only

---

## 📚 Advanced Usage

### **Custom Search Engines**

Edit `python_files/scraper.py` to add custom search engines:

```python
DARK_WEB_ENGINES = [
    "http://your-custom-onion-search.onion/search?q={query}",
    # ... existing engines
]
```

### **AI Model Configuration**

#### **Using Different Gemini Models**

```env
GEMINI_MODEL=gemini-1.5-pro  # or gemini-1.0-pro, etc.
```

#### **Using Different Ollama Models**

```bash
# Pull a model
ollama pull mistral

# Update .env
OLLAMA_MODEL=mistral
```

### **Adjusting Scraping Behavior**

```env
MAX_CONCURRENT_WORKERS=16    # More threads = faster but more resource-intensive
REQUEST_TIMEOUT_SECONDS=60   # Longer timeout for slow sites
DEFAULT_DARK_WEB_LIMIT=50    # More results per search
```

### **Customizing Startup Scripts**

The startup scripts are fully customizable. Edit them to:
- Change port numbers
- Add custom startup checks
- Integrate additional services
- Modify logging behavior

**Windows Example** (`start_windows.bat`):
```batch
REM Change Redis port
SET REDIS_PORT=6380

REM Add custom service
start "Custom Service" cmd /c my_service.exe
```

**Linux/macOS Example** (`start_linux.sh` or `start_mac.sh`):
```bash
# Change Redis port
REDIS_PORT=6380

# Add custom service
nohup custom_service > "$LOG_DIR/custom.log" 2>&1 &
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `pytest`
6. Commit your changes: `git commit -m 'Add amazing feature'`
7. Push to the branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Tor Project** for privacy-preserving network technology
- **Google Gemini** for advanced AI capabilities
- **Ollama** for local LLM inference
- **Flask** and **Socket.IO** communities
- All OSINT researchers and security professionals

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/itslaks/DONNA_AI/issues)
- **Discussions**: [GitHub Discussions](https://github.com/itslaks/DONNA_AI/discussions)
- **Documentation**: [Wiki](https://github.com/itslaks/DONNA_AI/wiki)

---

## 🗺️ Roadmap

- [x] Advanced caching layer
- [x] Performance monitoring
- [x] Threat intelligence integration
- [x] ML-based relevance scoring
- [x] Real-time collaboration
- [x] Multiple export formats (8 formats)
- [x] Entity relationship mapping
- [x] Query enhancement
- [ ] Database persistence (SQLAlchemy integration)
- [ ] User authentication and multi-tenancy
- [ ] Advanced visualization (network graphs, timelines)
- [ ] Scheduled/recurring searches
- [ ] Webhook notifications
- [ ] API authentication (JWT)
- [ ] Docker deployment
- [ ] Kubernetes helm charts
- [ ] Additional export formats (STIX, OpenIOC)
- [ ] Mobile application (iOS/Android)
- [ ] Browser extension for quick searches

---

## 📋 Quick Reference

### **Command Cheat Sheet**

#### **Windows**
```cmd
cd "starter files"
start_windows.bat    # Start background services
# Then manually: python app.py
stop_windows.bat     # Stop background services
```

#### **Linux**
```bash
cd "starter files"
chmod +x start_linux.sh stop_linux.sh
./start_linux.sh      # Start background services
# Then manually: python app.py
./stop_linux.sh       # Stop background services
```

#### **macOS**
```bash
cd "starter files"
chmod +x start_mac.sh stop_mac.sh
./start_mac.sh        # Start background services
# Then manually: python app.py
./stop_mac.sh         # Stop background services
```

#### **Common Commands**
```bash
redis-cli ping                    # Test Redis
curl http://localhost:5000/diag/health  # Health check
python app.py                     # Start Flask (manual)
```

### **File Structure**
```
donna-ai/
├── app.py                    # Flask application entry point
├── requirements.txt         # Python dependencies
├── .env                     # Configuration (create this)
│
├── python_files/            # Core Python modules
│   ├── __init__.py
│   ├── routes.py           # REST API endpoints
│   ├── worker.py           # RQ worker (optional)
│   ├── tasks.py            # Background task functions
│   ├── config.py           # Configuration management
│   ├── search_orchestrator.py  # Search coordination
│   ├── scraper.py          # Web scraping engine
│   ├── advanced_scraper.py # Enhanced scraping
│   ├── tor_manager.py      # Tor circuit management
│   ├── ai_provider.py      # AI integration (Gemini/Ollama)
│   ├── advanced_report_generator.py # Enhanced reports
│   ├── data_processor.py   # Entity extraction & analysis
│   ├── exporter.py         # Report export functions (8 formats)
│   ├── models.py           # Data models & storage
│   ├── utils.py            # Utility functions
│   ├── validators.py       # Input validation
│   ├── middleware.py       # Request/response middleware
│   ├── cache_manager.py    # Caching layer
│   ├── performance_monitor.py # Performance tracking
│   ├── collaboration.py    # Real-time collaboration
│   ├── threat_intelligence.py # Threat intel integration
│   ├── ml_relevance.py     # ML-based relevance scoring
│   ├── query_enhancer.py   # Query expansion
│   ├── entity_relationships.py # Entity relationship mapping
│   └── connection_pool.py  # HTTP connection pooling
│
├── starter files/          # Platform-specific startup scripts
│   ├── start_windows.bat   # 🪟 Windows: Start background services
│   ├── stop_windows.bat    # 🪟 Windows: Stop background services
│   ├── start_linux.sh      # 🐧 Linux: Start background services
│   ├── stop_linux.sh       # 🐧 Linux: Stop background services
│   ├── start_mac.sh        # 🍎 macOS: Start background services
│   ├── stop_mac.sh         # 🍎 macOS: Stop background services
│   └── README_STARTER_FILES.md  # Starter files documentation
│
├── static/                 # Frontend assets
│   ├── css/
│   │   ├── styles.css
│   │   ├── components.css
│   │   ├── animations.css
│   │   └── enhancements.css
│   ├── js/
│   │   ├── app.js              # Main application logic
│   │   ├── websocket-client.js # WebSocket client module
│   │   ├── report-renderer.js  # Report rendering module
│   │   ├── export-manager.js   # Export functionality
│   │   ├── theme-manager.js    # Dark/light theme management
│   │   ├── particles.js        # Particle animations
│   │   ├── realtime-analytics.js # Real-time analytics
│   │   ├── keyboard-shortcuts.js # Keyboard shortcuts
│   │   └── analytics-dashboard.js # Analytics dashboard
│   └── images/
│
├── templates/              # HTML templates
│   ├── index.html
│   └── errors/
│       ├── 404.html
│       └── 500.html
│
├── api/                    # API blueprint (legacy)
│   └── __init__.py
│
├── tests/                  # Test files
│   └── test_data_processor.py
│
└── logs/                   # Auto-generated logs
```

---

## 🎓 Learning Resources

### **OSINT Fundamentals**
- [OSINT Framework](https://osintframework.com/) - Comprehensive OSINT tool catalog
- [Bellingcat's Online Investigation Toolkit](https://bit.ly/bcattools) - Verification and investigation tools
- [IntelTechniques](https://inteltechniques.com/) - OSINT training and resources

### **Dark Web Research**
- [Tor Project Documentation](https://www.torproject.org/docs/) - Official Tor documentation
- [Dark Web OSINT Tools](https://github.com/apurvsinghgautam/dark-web-osint-tools) - Curated tool list
- [Ahmia](https://ahmia.fi/) - Dark web search engine

### **Python & Web Scraping**
- [Beautiful Soup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) - HTML/XML parsing
- [Requests Documentation](https://requests.readthedocs.io/) - HTTP library
- [Flask Documentation](https://flask.palletsprojects.com/) - Web framework

### **AI & LLMs**
- [Google Gemini API Docs](https://ai.google.dev/docs) - Gemini integration
- [Ollama Documentation](https://ollama.ai/docs) - Local LLM setup
- [Prompt Engineering Guide](https://www.promptingguide.ai/) - Effective AI prompting

---

## 🎨 Frontend Architecture

### **Modular JavaScript Structure**

The frontend is organized into focused modules for maintainability:

| Module | Purpose |
|--------|---------|
| `app.js` | Main application logic, state management, UI orchestration |
| `websocket-client.js` | WebSocket connection management and event handling |
| `report-renderer.js` | Report rendering and display logic |
| `export-manager.js` | Export functionality for all 8 formats |
| `theme-manager.js` | Dark/light theme management with persistence |
| `particles.js` | Particle animation effects |
| `realtime-analytics.js` | Real-time analytics and metrics display |
| `keyboard-shortcuts.js` | Keyboard shortcut handling |
| `analytics-dashboard.js` | Analytics dashboard and visualization |

### **CSS Architecture**

- `styles.css`: Core styles and layout
- `components.css`: Reusable component styles
- `animations.css`: Animation definitions
- `enhancements.css`: Visual enhancements and effects

---

## 🔬 Technical Details

### **Search Pipeline Flow**

```
1. User Submits Query
   ↓
2. Flask API receives request → Starts background thread
   ↓
3. Background thread executes search_task() from tasks.py
   ↓
4. Search Orchestrator initializes
   ├─ Initialize Tor Manager (if dark web mode)
   ├─ Establish Tor circuit
   └─ Send progress update (2%)
   ↓
5. Execute Searches (10-25%)
   ├─ Dark Web Search (Tor-enabled)
   │  ├─ Query .onion search engines
   │  ├─ Extract result links
   │  └─ Send progress update (15%)
   └─ Surface Web Search (direct)
      ├─ Query DuckDuckGo & others
      ├─ Extract result links
      └─ Send progress update (25%)
   ↓
6. Normalize & Deduplicate Results (25%)
   ↓
7. Batch Scraping (30-45%)
   ├─ Concurrent fetching (8-16 threads)
   ├─ Extract main content with BeautifulSoup
   ├─ Apply anti-detection headers
   └─ Send progress updates
   ↓
8. Data Processing (55%)
   ├─ Entity extraction (regex-based)
   │  ├─ Emails
   │  ├─ IP addresses
   │  ├─ Domains
   │  └─ File hashes
   ├─ Statistics aggregation
   └─ Confidence scoring
   ↓
9. AI Report Generation (70%)
   ├─ Build unified prompt
   ├─ Try Cloud LLM (Gemini)
   │  ├─ Success → Parse JSON response
   │  └─ Fail → Fallback to Local LLM
   ├─ Try Local LLM (Ollama)
   │  ├─ Success → Parse JSON response
   │  └─ Fail → Deterministic fallback
   └─ Structure final report
   ↓
10. Finalize & Store (100%)
    ├─ Save to models/database
    ├─ Send completion event via Socket.IO
    └─ Return full results to frontend
```

### **Tor Circuit Management**

```python
# Automatic circuit lifecycle:

1. Detection Phase
   ├─ Scan ports [9050, 9150, 9151, 9052]
   ├─ Check if port is open
   └─ Verify with check.torproject.org API

2. Connection Phase
   ├─ Found existing Tor → Use it
   └─ No Tor found → Start embedded Tor
      ├─ Locate tor executable
      ├─ Generate torrc config
      ├─ Start process
      └─ Wait for bootstrap (60s timeout)

3. Health Monitoring
   ├─ Background thread checks every 120s
   ├─ Verify circuit with API call
   ├─ Track consecutive failures
   └─ Attempt recovery if unhealthy

4. Circuit Renewal
   ├─ Send NEWNYM signal via control port
   ├─ Or reconnect if control unavailable
   └─ Update circuit timestamp
```

### **AI Provider Fallback Chain**

```
User selects provider mode
         ↓
    ┌────┴────┐
    │         │
  cloud     local
    │         │
    ↓         ↓
 Gemini    Ollama
    │         │
    ├─ Success → Return structured JSON
    │
    ├─ Fail ──→ Try Ollama
    │           │
    │           ├─ Success → Return JSON
    │           │
    │           └─ Fail ──→ Deterministic Fallback
    │                      (Regex-based report)
    │
    └─ All modes arrive here if needed:
       Deterministic Report Generator
       ├─ Entity lists
       ├─ Source metadata
       ├─ Basic statistics
       └─ No AI synthesis
```

### **Caching Architecture**

```
Request → Cache Manager
    ↓
    ├─ Check LRU Cache
    │  ├─ Hit → Return cached result
    │  └─ Miss → Continue
    ↓
    ├─ Check TTL
    │  ├─ Expired → Remove from cache
    │  └─ Valid → Use cached data
    ↓
    └─ Cache new result
       ├─ Evict LRU if at max size
       └─ Store with timestamp
```

### **Threat Intelligence Flow**

```
Entity Extraction
    ↓
    ├─ IP Address → AbuseIPDB, VirusTotal
    ├─ Domain → VirusTotal, OTX
    ├─ Hash → VirusTotal
    ├─ URL → VirusTotal
    └─ Email → OTX
    ↓
Aggregate Results
    ↓
Calculate Threat Score
    ↓
Enrich Report
```

### **ML Relevance Scoring**

```
Search Results
    ↓
TF-IDF Vectorization
    ├─ Query vector
    └─ Result vectors
    ↓
Cosine Similarity Calculation
    ↓
Relevance Scores
    ↓
Result Ranking
```

---

## 🌟 Best Practices

### **For OSINT Researchers**

1. **Always verify sources** - Cross-reference findings across multiple sources
2. **Document methodology** - Export reports with full source attribution
3. **Use appropriate modes**:
   - Dark web for underground marketplaces, forums, leaks
   - Surface web for news, public records, social media
   - Both for comprehensive investigation

4. **Manage Tor carefully**:
   - Renew circuits between sensitive searches
   - Don't mix personal and research activities
   - Use VPN + Tor for enhanced privacy

5. **Entity extraction tips**:
   - Export JSON/CSV for further analysis
   - Use extracted IOCs in threat intel platforms
   - Correlate entities across multiple searches

### **For System Administrators**

1. **Resource management**:
   ```env
   # High-volume deployments
   MAX_CONCURRENT_WORKERS=16
   DEFAULT_DARK_WEB_LIMIT=50
   DEFAULT_SURFACE_WEB_LIMIT=100
   ```

2. **Production hardening**:
   - Use strong `SECRET_KEY`
   - Enable `SESSION_COOKIE_SECURE=1`
   - Implement rate limiting
   - Use reverse proxy (nginx/Apache)
   - Enable HTTPS/TLS

3. **Monitoring**:
   - Check worker logs regularly
   - Monitor Redis memory usage
   - Track Tor circuit health
   - Set up log rotation

4. **Backup**:
   ```bash
   # Backup search history (when database persistence is implemented)
   redis-cli SAVE
   ```

### **For Developers**

1. **Code organization**:
   - Follow existing module structure
   - Add tests for new features
   - Document public APIs
   - Use type hints

2. **Adding search engines**:
   ```python
   # python_files/scraper.py
   DARK_WEB_ENGINES.append(
       "http://your-engine.onion/search?q={query}"
   )
   ```

3. **Custom entity extractors**:
   ```python
   # python_files/data_processor.py
   def extract_custom_entity(text: str) -> List[str]:
       pattern = r'your-regex-here'
       return re.findall(pattern, text)
   ```

4. **AI provider extensions**:
   ```python
   # python_files/ai_provider.py
   def _call_custom_llm(prompt: str) -> Dict[str, Any]:
       # Your implementation
       pass
   ```

---

## 🐛 Known Issues & Limitations

### **Current Limitations**

1. **Search Scope**:
   - Limited to configured search engines
   - Some .onion sites may be unreachable
   - Rate limiting may affect result volume

2. **Entity Extraction**:
   - Regex-based (not ML-powered)
   - May have false positives/negatives
   - Context-free extraction

3. **AI Reports**:
   - Dependent on LLM availability
   - Quality varies by model
   - May hallucinate if data is sparse

4. **Performance**:
   - Scraping is I/O bound
   - Large result sets (100+) can be slow
   - Tor adds latency to dark web searches

5. **Storage**:
   - Currently in-memory (session-based)
   - No persistent database yet
   - History lost on restart

### **Planned Improvements**

See [Roadmap](#-roadmap) section for upcoming features.

### **Reporting Issues**

When reporting bugs, please include:
- Operating system and version
- Python version: `python --version`
- Error messages (full traceback)
- Steps to reproduce
- Log files from `logs/` directory (Windows) or console output

**Create an issue**: [GitHub Issues](https://github.com/itslaks/DONNA_AI/issues/new)

---

## 🔐 Privacy & Legal Notice

### **Privacy Statement**

DONNA AI is designed with privacy in mind:

- ✅ **Local Processing**: All data stays on your machine
- ✅ **No Telemetry**: No usage statistics or tracking
- ✅ **Tor Integration**: Anonymous dark web access
- ✅ **Local LLM Option**: Keep sensitive data off cloud AI
- ✅ **No External Storage**: Search history is local only

**When using Cloud AI (Gemini)**:
- Search queries and results are sent to Google's API
- Subject to Google's privacy policy and terms of service
- Consider using Local LLM mode for sensitive investigations

### **Legal Disclaimer**

⚠️ **IMPORTANT**: This tool is provided for **lawful purposes only**.

**Acceptable Use:**
- ✅ Cybersecurity research and threat intelligence
- ✅ Investigative journalism and fact-checking
- ✅ Academic research and education
- ✅ Corporate due diligence and risk assessment
- ✅ Law enforcement (within legal authority)
- ✅ Personal awareness and education

**Prohibited Use:**
- ❌ Illegal hacking or unauthorized access
- ❌ Harassment, stalking, or doxxing
- ❌ Copyright infringement or piracy
- ❌ Fraud or identity theft
- ❌ Any activity violating local, state, or federal laws

**User Responsibilities:**
1. Comply with all applicable laws and regulations
2. Respect website terms of service and robots.txt
3. Obtain proper authorization before investigating organizations
4. Verify and corroborate findings before acting on intelligence
5. Use responsibly and ethically

**Developers' Disclaimer:**
The developers of DONNA AI assume **no liability** for misuse of this tool. Users are solely responsible for their actions and any legal consequences. This tool does not constitute legal advice or authorization to access any computer system or network.

---

## 📖 FAQ

### **General Questions**

**Q: Do I need to install Tor Browser?**  
A: Not required. DONNA AI can use embedded Tor, but Tor Browser makes setup easier on Windows.

**Q: Can I use this without internet?**  
A: Partially. The scraping requires internet, but you can analyze already-scraped data offline.

**Q: Is this tool free?**  
A: Yes, DONNA AI is open source (MIT License). Cloud AI (Gemini) may have costs depending on usage.

**Q: What's the difference between Cloud and Local LLM?**  
A:
- **Cloud (Gemini)**: More powerful, requires API key, sends data to Google
- **Local (Ollama)**: Privacy-focused, runs on your machine, may be slower

### **Technical Questions**

**Q: Why does the worker use SimpleWorker on Windows?**  
A: Windows doesn't support `fork()` system call. SimpleWorker uses threading instead of forking. Note: The main search execution uses threading directly (via `tasks.py`), so the RQ worker is optional.

**Q: Can I run multiple workers?**  
A: The system uses threading for background tasks by default. The RQ worker (`python_files/worker.py`) is optional. If using RQ, you can start multiple instances in separate terminals.

**Q: How do I change the Flask port?**  
A: Set `PORT=5001` in your `.env` file.

**Q: Can I use a remote Redis instance?**  
A: Yes! Update `REDIS_URL` in `.env`:
```env
REDIS_URL=redis://username:password@hostname:6379/0
```

**Q: How do I add more search engines?**  
A: Edit `DARK_WEB_ENGINES` or `CLEARNET_ENGINES` lists in `python_files/scraper.py`.

### **Troubleshooting Questions**

**Q: Search stuck at 5%?**  
A: Check worker logs. Common causes:
- Worker not running
- Redis connection failed
- Tor circuit issues (for dark web)

**Q: Getting empty results?**  
A: Try:
- More specific search terms
- Different search mode (surface vs dark)
- Check internet connection
- Verify Tor is working (for dark web)

**Q: AI report generation failed?**  
A: System will fall back automatically. Check:
- `GEMINI_API_KEY` is correct
- API quotas not exceeded
- Ollama is running (for local mode)

---

## 🆕 New Features & Enhancements

### **Performance & Optimization**
- **Advanced Caching**: LRU cache with TTL for search results, scraped content, and entity extractions
- **Performance Monitoring**: Real-time metrics collection with detailed timing analysis
- **Connection Pooling**: HTTP connection reuse for improved efficiency
- **Query Enhancement**: Automatic query expansion and optimization

### **Intelligence & Analysis**
- **Threat Intelligence Integration**: 
  - VirusTotal for file/URL analysis
  - AbuseIPDB for IP reputation
  - OTX (AlienVault) for threat indicators
  - Shodan and Censys support (with API keys)
- **ML-Powered Relevance**: TF-IDF vectorization and cosine similarity for intelligent result ranking
- **Entity Relationships**: Automatic mapping of relationships between extracted entities
- **Advanced Report Generation**: Enhanced reports with entity graphs and threat scores

### **Collaboration**
- **Real-Time Collaboration**: 
  - Shared search sessions
  - Comments and annotations on results
  - Live user presence
  - Collaborative filtering and tagging

### **Export Formats**
Now supports **8 export formats**:
- PDF (professional briefing)
- Markdown (documentation)
- JSON (machine-readable)
- CSV (spreadsheet)
- XML (structured data)
- HTML (web-viewable)
- Excel/XLSX (advanced spreadsheets)
- YAML (configuration-friendly)

### **Frontend Enhancements**
- **Modular Architecture**: Separated JavaScript into focused modules
- **Theme Management**: Dark/light mode with persistence
- **Real-Time Analytics**: Live performance dashboards
- **Keyboard Shortcuts**: Power user productivity features
- **Particle Animations**: Enhanced visual experience
- **Export Manager**: Streamlined export workflow
- **Premium Animations**: 40+ custom animation types with GPU acceleration
- **Performance Monitoring**: Real-time FPS tracking and auto-optimization
- **Copy/Paste System**: Comprehensive clipboard management with history
- **Quick Features**: Auto-save, bookmarks, templates, drag-and-drop
- **Interactive Effects**: 3D tilt, magnetic hover, ripple effects
- **Authentication UI**: Beautiful login/register modal with session management

### **Security & Validation**
- **Input Validation**: Comprehensive request validation and sanitization
- **Security Headers**: Enhanced security headers (CSP, HSTS, etc.)
- **Request Middleware**: Centralized request/response processing
- **Error Handling**: Production-grade error handling with detailed logging

---

## 🎁 Bonus: Community Resources

### **Example Queries**

**Cybersecurity Research:**
```
"CVE-2024 exploit code"
"zero-day vulnerability 2024"
"ransomware payment addresses"
"malware samples hash"
```

**Threat Intelligence:**
```
"APT group TTPs"
"phishing campaign indicators"
"botnet C2 servers"
"compromised credentials domain.com"
```

**Investigative Journalism:**
```
"company name data breach"
"leaked documents scandal"
"whistleblower allegations"
"corporate fraud evidence"
```

**Dark Web Research:**
```
"marketplace name vendor ratings"
"stolen credit cards shop"
"database dumps 2024"
"ransomware negotiation"
```

### **Integration Examples**

**Using DONNA AI in automation:**

```python
import requests

# Start search
response = requests.post('http://localhost:5000/api/search', json={
    'query': 'your query here',
    'mode': 'both',
    'advanced': {'provider_mode': 'cloud'}
})

search_id = response.json()['search_id']

# Poll for results
import time
while True:
    status = requests.get(f'http://localhost:5000/api/search/{search_id}/status')
    data = status.json()
    
    if data['status'] == 'completed':
        report = data['result']['report']
        print(report['executive_summary'])
        break
    
    time.sleep(5)
```

**Export automation:**

```python
# Export as PDF
requests.post('http://localhost:5000/api/export', json={
    'format': 'pdf',
    'report': report_data
})
```

### **Recommended Workflows**

**1. Quick Reconnaissance**
```
Surface Web Only → Cloud AI → PDF Export
```

**2. Deep Investigation**
```
Both Modes → Local AI (privacy) → JSON Export → Further Analysis
```

**3. Continuous Monitoring**
```
Scheduled searches → CSV Export → Feed to SIEM/TIP
```

---

## 🚀 Getting Help

### **Support Channels**

1. **📖 Documentation**: Start here - you're reading it!
2. **🐛 Bug Reports**: [GitHub Issues](https://github.com/itslaks/DONNA_AI/issues)
3. **💬 Discussions**: [GitHub Discussions](https://github.com/itslaks/DONNA_AI/discussions)
4. **📧 Email**: sjlakshan04@gmail.com (for private inquiries)

### **Before Asking for Help**

Please check:
- ✅ Ran startup script (`start_windows.bat`, `start_linux.sh`, or `start_mac.sh`)
- ✅ Started Flask manually (`python app.py`)
- ✅ Read relevant troubleshooting section
- ✅ Checked existing GitHub issues
- ✅ Reviewed log files in `logs/` directory
- ✅ Tried restarting services

### **When Asking for Help**

Include:
- Operating system and version
- Python version
- Error messages (full output)
- Steps you've already tried
- Relevant log excerpts

---

## 🎉 Thank You!

Thank you for choosing DONNA AI for your OSINT research!

**If this tool has been helpful:**
- ⭐ **Star** the repository on GitHub
- 🐛 **Report bugs** to help improve it
- 💡 **Suggest features** in Discussions
- 🔄 **Share** with your community
- 🤝 **Contribute** code or documentation

---

<div align="center">

### **🔍 DONNA AI – Intelligence Gathering, Simplified**

**Powerful • Private • Professional**

[![GitHub stars](https://img.shields.io/github/stars/itslaks/DONNA_AI?style=social)](https://github.com/itslaks/DONNA_AI/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/itslaks/DONNA_AI?style=social)](https://github.com/itslaks/DONNA_AI/network/members)

[🏠 Home](https://github.com/itslaks/DONNA_AI) • 
[📖 Docs](https://github.com/itslaks/DONNA_AI/wiki) • 
[🐛 Issues](https://github.com/itslaks/DONNA_AI/issues) • 
[💬 Discussions](https://github.com/itslaks/DONNA_AI/discussions)

---

**⚡ Quick Start Commands:**

```cmd
# Windows One-Liner
git clone https://github.com/itslaks/DONNA_AI.git && cd donna-ai && cd "starter files" && start_windows.bat
# Then manually: python app.py
```

```bash
# Linux One-Liner  
git clone https://github.com/itslaks/DONNA_AI.git && cd donna-ai && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt && cd "starter files" && chmod +x start_linux.sh && ./start_linux.sh
# Then manually: python app.py
```

```bash
# macOS One-Liner  
git clone https://github.com/itslaks/DONNA_AI.git && cd donna-ai && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt && cd "starter files" && chmod +x start_mac.sh && ./start_mac.sh
# Then manually: python app.py
```

---

<sub> Built with ❤️ for the Tech Community </sub>

</div>
