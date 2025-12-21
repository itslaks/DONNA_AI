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

### **AI-Powered Intelligence Reports**
- 🤖 **Multi-Provider AI Support**:
  - **Cloud LLM (Gemini)**: Primary AI provider for advanced analysis
  - **Local LLM (Ollama)**: Privacy-focused local processing with automatic fallback
  - **Offline Mode**: Deterministic report generation when AI is unavailable
- 📊 **Professional Reports**: Structured intelligence reports with executive summaries, findings, confidence scores, and source indexing
- 🎨 **Multiple Export Formats**: PDF, Markdown, JSON, and CSV exports

### **Real-Time Processing**
- ⚡ **WebSocket Streaming**: Live progress updates during search execution
- 🔄 **Background Jobs**: Non-blocking search processing using threading (Windows-compatible)
- 📈 **Progress Tracking**: Phase-by-phase status updates (Initializing → Searching → Scraping → Processing → AI Analysis)
- 🔧 **Optional RQ Support**: Redis Queue worker available for distributed processing

### **Advanced Capabilities**
- 🛡️ **Tor Integration**: Automatic Tor circuit management with embedded Tor support
- 🔍 **Entity Extraction**: Automated extraction of emails, IPs, domains, hashes, and other IOCs
- 🧩 **Pattern Analysis**: Confidence scoring and relationship mapping
- 🔐 **Security-First**: Rate limiting, request sanitization, and anti-detection measures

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
| `app.py` | Flask application factory, Socket.IO integration, session management |
| `python_files/routes.py` | REST API endpoints for search, status, history, exports |
| `python_files/worker.py` | RQ worker process for background job execution (optional) |
| `python_files/tasks.py` | Background task functions using threading (Windows-compatible) |
| `python_files/search_orchestrator.py` | Main search coordination and workflow management |
| `python_files/scraper.py` | Web scraping engine with anti-detection and concurrent fetching |
| `python_files/tor_manager.py` | Tor circuit management, health monitoring, embedded Tor support |
| `python_files/ai_provider.py` | Multi-provider AI integration (Gemini, Ollama, fallback) |
| `python_files/data_processor.py` | Entity extraction, pattern analysis, confidence scoring |
| `python_files/exporter.py` | Report export in PDF, Markdown, JSON, CSV formats |
| `python_files/models.py` | Data models and in-memory storage layer |
| `python_files/config.py` | Centralized configuration management |
| `python_files/utils.py` | Utility functions and helpers |

---

## 🚀 Quick Start

### **Prerequisites**

- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **Redis Server** ([Windows](https://github.com/microsoftarchive/redis/releases) | [Linux/macOS](https://redis.io/download))
- **Tor Browser** (optional, for dark web searches) ([Download](https://www.torproject.org/download/))
- **Gemini API Key** (optional, for cloud AI) ([Get Key](https://makersuite.google.com/app/apikey))

---

## 📦 Installation & Setup

### **🪟 Option A: Automated Setup (Windows - RECOMMENDED)**

DONNA AI includes powerful batch scripts for Windows that automate the entire setup and operation process.

#### **🎬 One-Click Complete Setup**

```cmd
# 1. Clone the repository
git clone https://github.com/yourusername/donna-ai.git
cd donna-ai

# 2. Run system check (checks all prerequisites)
check_system.bat

# 3. Start everything with one command
start_all.bat
```

That's it! The system will automatically:
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Start Redis server
- ✅ Start Tor service (if available)
- ✅ Launch RQ worker
- ✅ Start Flask application

**Access the platform:** Open `http://localhost:5000` in your browser

---

#### **📜 Available Batch Scripts**

All batch scripts are located in the `starter files/` directory.

| Script | Description | Usage |
|--------|-------------|-------|
| **`starter files/check_system.bat`** | Validates all system requirements | Run before first use |
| **`starter files/start_all.bat`** | Starts all services (Redis, Tor, Worker, Flask) | One-click startup |
| **`starter files/start_worker.bat`** | Starts only the RQ worker (optional) | Manual worker control |
| **`starter files/start_app.bat`** | Starts only Flask application | Manual Flask control |
| **`starter files/stop_all.bat`** | Stops all DONNA AI services | Clean shutdown |
| **`starter files/check_health.bat`** | Health check for all services | Diagnostic tool |

---

#### **🔧 Detailed Windows Setup Steps**

##### **Step 1: System Check**

```cmd
cd "starter files"
check_system.bat
```

Or from project root:
```cmd
"starter files\check_system.bat"
```

**What it checks:**
- ✓ Python 3.8+ installation
- ✓ pip package manager
- ✓ Redis availability (port 6379)
- ✓ Tor availability (port 9050)
- ✓ Virtual environment existence
- ✓ Configuration file (.env)

**Expected Output:**
```
========================================================================
                   DONNA AI - System Requirements Check
========================================================================

[CHECK] Python 3.8+
Python 3.11.0
[PASS]

[CHECK] pip
[PASS] pip is available

[CHECK] Redis
[WARN] Redis not running (will be started automatically)

[CHECK] Tor
[WARN] Tor not running (will use embedded Tor if available)

[CHECK] Virtual Environment
[PASS] Virtual environment exists

[CHECK] Configuration File
[PASS] .env file exists

========================================================================
                        SYSTEM CHECK SUMMARY
========================================================================
Tests Passed: 4
Tests Failed: 0

[RESULT] System is ready! You can now run start_all.bat
```

---

##### **Step 2: Start All Services**

```cmd
cd "starter files"
start_all.bat
```

Or from project root:
```cmd
"starter files\start_all.bat"
```

**What it does:**

1. **🐍 Virtual Environment**
   - Creates `venv` if not exists
   - Activates Python virtual environment
   - Installs/updates all dependencies from `requirements.txt`

2. **📦 Redis Server**
   - Searches for Redis in common locations:
     - `redis\redis-server.exe`
     - `C:\Program Files\Redis\redis-server.exe`
     - System PATH
   - Starts Redis on port 6379
   - Creates log directory for debugging

3. **🧅 Tor Service**
   - Searches for Tor in:
     - Tor Browser installations
     - System PATH
   - Generates temporary `torrc` configuration
   - Starts Tor on ports 9050 (SOCKS) and 9051 (Control)
   - Waits for bootstrap (up to 60 seconds)

4. **⚙️ RQ Worker**
   - Launches background job processor
   - Connects to Redis queue
   - Uses Windows-compatible worker configuration
   - Displays live processing logs

5. **🌐 Flask Application**
   - Starts web server on port 5000
   - Enables Socket.IO for real-time updates
   - Serves frontend UI

**Expected Output:**
```
========================================================================
                   DONNA AI - OSINT Platform
                     Complete System Startup
========================================================================

This will start:
  - Redis Server
  - Tor Service
  - RQ Worker (background jobs)
  - Flask Application (web interface)

[1/6] Checking Python installation...
[OK] Python is installed

[2/6] Checking Python virtual environment...
[OK] Virtual environment activated

[3/6] Checking Python dependencies...
[OK] Dependencies already installed

[4/6] Checking Redis server...
Found Redis at: C:\Program Files\Redis\redis-server.exe
Starting Redis server...
[OK] Redis server started successfully

[5/6] Checking Tor connection...
Found Tor at: C:\Program Files\Tor Browser\Browser\TorBrowser\Tor\tor.exe
Starting Tor service...
Waiting for Tor to bootstrap (this may take 30-60 seconds)...
[OK] Tor started successfully

[6/6] Starting DONNA AI RQ Worker...

========================================================================
                     WORKER IS NOW RUNNING
========================================================================

The worker will process search jobs from the DONNA AI application.
Press Ctrl+C to stop the worker.
```

---

##### **Step 3: Individual Service Control (Optional)**

**Start Worker Only:**
```cmd
cd "starter files"
start_worker.bat
```

**Start Flask App Only:**
```cmd
cd "starter files"
start_app.bat
```

**Stop All Services:**
```cmd
cd "starter files"
stop_all.bat
```

---

#### **🛠️ Windows Troubleshooting**

##### **Issue: "Redis not found"**

**Solution 1: Download Redis for Windows**
```cmd
# Download from:
https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.msi

# Install to: C:\Program Files\Redis
# Then run: start_all.bat
```

**Solution 2: Use WSL (Windows Subsystem for Linux)**
```cmd
# In WSL terminal:
sudo apt update
sudo apt install redis-server
redis-server

# Keep WSL terminal open and run start_all.bat in Windows
```

**Solution 3: Use Docker**
```cmd
docker run -d -p 6379:6379 redis
# Then run: cd "starter files" && start_all.bat
```

---

##### **Issue: "Tor not found"**

**Solution 1: Install Tor Browser (Easiest)**
```
1. Download from: https://www.torproject.org/download/
2. Install to default location
3. Close Tor Browser (don't need it running)
4. Run: cd "starter files" && start_all.bat
```

**Solution 2: Use Embedded Tor**
```
DONNA AI will automatically attempt to start embedded Tor.
Just ensure TOR_ENABLED=1 in .env file.
```

**Solution 3: Dark web searches will be skipped**
```
Surface web searches will still work fine.
```

---

##### **Issue: Worker Not Processing**

**Symptoms:** Search stuck at "queued"

**Diagnostic Steps:**
```cmd
# 1. Check if worker window is open
#    Look for "DONNA AI - Worker" window

# 2. Check worker logs
type logs\worker_YYYYMMDD.log

# 3. Restart worker
# Close worker window (Ctrl+C)
cd "starter files"
start_worker.bat

# 4. Check Redis connection
redis-cli ping
# Should return: PONG
```

---

##### **Issue: Port Already in Use**

**Error:** `Port 5000 is already in use`

**Solution:**
```cmd
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Or change port in .env
PORT=5001

# Then restart
cd "starter files"
stop_all.bat
start_all.bat
```

---

### **🐧 Option B: Manual Setup (Linux/macOS/Windows)**

#### **1. Clone Repository**

```bash
git clone https://github.com/yourusername/donna-ai.git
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
MAX_CONCURRENT_WORKERS=8
REQUEST_TIMEOUT_SECONDS=30
DEFAULT_DARK_WEB_LIMIT=25
DEFAULT_SURFACE_WEB_LIMIT=40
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

#### **7. Start RQ Worker (Optional)**

```bash
# In a new terminal (with venv activated)
# Note: The system uses threading by default, RQ worker is optional
python python_files/worker.py
```

#### **8. Start Flask Application**

```bash
# In another terminal (with venv activated)
python app.py
```

#### **9. Access the Platform**

Open your browser to: **http://localhost:5000**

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

---

### **🖥️ Windows Daily Usage (Automated)**

#### **Starting Your Workday**

```cmd
# Single command to start everything
cd "starter files"
start_all.bat
```

Or from project root:
```cmd
"starter files\start_all.bat"
```

**What happens:**
1. ✅ Checks system status
2. ✅ Starts Redis (if needed)
3. ✅ Starts Tor (if available)
4. ✅ Launches RQ worker in background (optional - system uses threading by default)
5. ✅ Opens Flask app
6. ✅ Opens browser automatically

**You'll see windows for:**
- **Worker Window** (if RQ worker is started): Background job processing (minimize this)
- **Flask Window**: Web server logs (minimize this)

#### **Using the Platform**

1. Browser opens automatically to `http://localhost:5000`
2. Enter your OSINT query
3. Select search scope (both/dark/surface)
4. Watch real-time progress
5. Review and export reports

#### **Ending Your Workday**

```cmd
# Clean shutdown of all services
cd "starter files"
stop_all.bat
```

**Or simply close the windows:**
- Close worker window (Ctrl+C)
- Close Flask window (Ctrl+C)
- Services stop automatically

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

### **Server → Client**

- `connection_ack`: Connection confirmation
- `search_progress`: Real-time search updates
  ```javascript
  {
    search_id: 'xxx',
    phase: 'scraping',
    progress: 45,
    message: 'Scraping complete',
    scraped_sources: 23
  }
  ```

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
C:\path\to\donna-ai\starter files\start_all.bat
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
start_all.bat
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
1. Check worker is running: Look for "Starting DONNA AI RQ Worker" in terminal
2. Verify Redis connection: Worker logs should show "Connected to Redis"
3. Check for errors in worker terminal
4. Restart worker: 
   - Windows: Close worker window, run `cd "starter files" && start_worker.bat`
   - Linux/macOS: `Ctrl+C` then `python python_files/worker.py`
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

### **Customizing Batch Scripts (Windows)**

The batch scripts are fully customizable. Edit them to:
- Change port numbers
- Add custom startup checks
- Integrate additional services
- Modify logging behavior

Example customization in `start_all.bat`:
```batch
REM Add custom service
echo Starting custom service...
start "Custom Service" cmd /c my_service.exe

REM Change Redis port
SET REDIS_PORT=6380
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

- **Issues**: [GitHub Issues](https://github.com/yourusername/donna-ai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/donna-ai/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/donna-ai/wiki)

---

## 🗺️ Roadmap

- [ ] Database persistence (SQLAlchemy integration)
- [ ] User authentication and multi-tenancy
- [ ] Advanced visualization (network graphs, timelines)
- [ ] Scheduled/recurring searches
- [ ] Webhook notifications
- [ ] API authentication (JWT)
- [ ] Docker deployment
- [ ] Kubernetes helm charts
- [ ] Additional export formats (STIX, OpenIOC)
- [ ] Machine learning for entity relationship extraction
- [ ] Mobile application (iOS/Android)
- [ ] Browser extension for quick searches

---

## 📋 Quick Reference

### **Command Cheat Sheet**

#### **Windows**
```cmd
cd "starter files"
check_system.bat      # Check prerequisites
start_all.bat         # Start everything
start_worker.bat      # Start worker only (optional)
start_app.bat         # Start Flask only
stop_all.bat          # Stop all services
```

#### **Linux/macOS**
```bash
source venv/bin/activate   # Activate venv
python python_files/worker.py  # Start worker (optional)
python app.py              # Start Flask app
redis-cli ping            # Test Redis
curl http://localhost:5000/diag/health  # Health check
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
│   ├── tor_manager.py      # Tor circuit management
│   ├── ai_provider.py      # AI integration (Gemini/Ollama)
│   ├── data_processor.py   # Entity extraction & analysis
│   ├── exporter.py         # Report export functions
│   ├── models.py           # Data models & storage
│   └── utils.py            # Utility functions
│
├── starter files/          # Windows batch scripts
│   ├── start_all.bat       # 🪟 Start everything
│   ├── start_worker.bat    # 🪟 Start worker only
│   ├── start_app.bat      # 🪟 Start Flask only
│   ├── stop_all.bat        # 🪟 Stop all services
│   ├── check_system.bat    # 🪟 System check
│   └── check_health.bat    # 🪟 Health check
│
├── static/                 # Frontend assets
│   ├── css/
│   ├── js/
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

**Create an issue**: [GitHub Issues](https://github.com/yourusername/donna-ai/issues/new)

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
2. **🐛 Bug Reports**: [GitHub Issues](https://github.com/yourusername/donna-ai/issues)
3. **💬 Discussions**: [GitHub Discussions](https://github.com/yourusername/donna-ai/discussions)
4. **📧 Email**: support@your-domain.com (for private inquiries)

### **Before Asking for Help**

Please check:
- ✅ Ran `check_system.bat` (Windows) or verified prerequisites
- ✅ Read relevant troubleshooting section
- ✅ Checked existing GitHub issues
- ✅ Reviewed log files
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

[![GitHub stars](https://img.shields.io/github/stars/yourusername/donna-ai?style=social)](https://github.com/yourusername/donna-ai/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/yourusername/donna-ai?style=social)](https://github.com/yourusername/donna-ai/network/members)

[🏠 Home](https://github.com/yourusername/donna-ai) • 
[📖 Docs](https://github.com/yourusername/donna-ai/wiki) • 
[🐛 Issues](https://github.com/yourusername/donna-ai/issues) • 
[💬 Discussions](https://github.com/yourusername/donna-ai/discussions)

---

**⚡ Quick Start Commands:**

```cmd
# Windows One-Liner
git clone https://github.com/yourusername/donna-ai.git && cd donna-ai && cd "starter files" && start_all.bat
```

```bash
# Linux/macOS One-Liner  
git clone https://github.com/yourusername/donna-ai.git && cd donna-ai && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python python_files/worker.py & python app.py
```

---

<sub>Built with ❤️ for the Tech Community | MIT License | 2026</sub>

</div>