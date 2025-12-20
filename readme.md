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
- 🔄 **Background Jobs**: Non-blocking search processing with Redis Queue (RQ)
- 📈 **Progress Tracking**: Phase-by-phase status updates (Initializing → Searching → Scraping → Processing → AI Analysis)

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
│   Redis    │            │  RQ Workers   │
│   Queue    │◄──────────►│  (worker.py)  │
└────────────┘            └────────┬──────┘
                                   │
                          ┌────────▼──────────┐
                          │ Search Orchestrator│
                          │ (search_orchestr.) │
                          └────────┬───────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
      ┌─────▼──────┐      ┌───────▼────────┐    ┌───────▼──────┐
      │   Scraper   │      │  Tor Manager   │    │ AI Provider  │
      │ (scraper.py)│      │(tor_manager.py)│    │(ai_provider.)│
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
| `routes.py` | REST API endpoints for search, status, history, exports |
| `worker.py` | RQ worker process for background job execution |
| `search_orchestrator.py` | Main search coordination and workflow management |
| `scraper.py` | Web scraping engine with anti-detection and concurrent fetching |
| `tor_manager.py` | Tor circuit management, health monitoring, embedded Tor support |
| `ai_provider.py` | Multi-provider AI integration (Gemini, Ollama, fallback) |
| `data_processor.py` | Entity extraction, pattern analysis, confidence scoring |
| `exporter.py` | Report export in PDF, Markdown, JSON, CSV formats |
| `models.py` | Data models and in-memory storage layer |
| `config.py` | Centralized configuration management |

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
git clone https://github.com/itslaks/DONNA_AI.git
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

| Script | Description | Usage |
|--------|-------------|-------|
| **`check_system.bat`** | Validates all system requirements | Run before first use |
| **`start_all.bat`** | Starts all services (Redis, Tor, Worker, Flask) | One-click startup |
| **`start_worker.bat`** | Starts only the RQ worker | Manual worker control |
| **`start_app.bat`** | Starts only Flask application | Manual Flask control |
| **`stop_all.bat`** | Stops all DONNA AI services | Clean shutdown |

---

#### **🔧 Detailed Windows Setup Steps**

##### **Step 1: System Check**

```cmd
check_system.bat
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
start_all.bat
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
start_worker.bat
```

**Start Flask App Only:**
```cmd
start_app.bat
```

**Stop All Services:**
```cmd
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
# Then run: start_all.bat
```

---

##### **Issue: "Tor not found"**

**Solution 1: Install Tor Browser (Easiest)**
```
1. Download from: https://www.torproject.org/download/
2. Install to default location
3. Close Tor Browser (don't need it running)
4. Run: start_all.bat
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
stop_all.bat
start_all.bat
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

#### **7. Start RQ Worker**

```bash
# In a new terminal (with venv activated)
python worker.py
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
start_all.bat
```

**What happens:**
1. ✅ Checks system status
2. ✅ Starts Redis (if needed)
3. ✅ Starts Tor (if available)
4. ✅ Launches worker in background
5. ✅ Opens Flask app
6. ✅ Opens browser automatically

**You'll see TWO windows:**
- **Worker Window**: Background job processing (minimize this)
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
pytest tests/test_scraper.py -v
```

---

## 🛠️ Troubleshooting

### **Windows-Specific Issues**

#### **Issue: Batch script won't run**

**Error:** "Windows cannot find the batch file"

**Solution:**
```cmd
# Run from the correct directory
cd C:\path\to\donna-ai

# Or use full path
C:\path\to\donna-ai\start_all.bat
```

---

#### **Issue: Virtual environment activation fails**

**Error:** "cannot be loaded because running scripts is disabled"

**Solution:**
```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try again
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
   - Windows: Close worker window, run `start_worker.bat`
   - Linux/macOS: `Ctrl+C` then `python worker.py`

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

Edit `scraper.py` to add custom search engines:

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

- **Issues**: [GitHub Issues](https://github.com/itslaks/DONNA_AI/issues)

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

⚠️ Disclaimer: This tool is intended for legitimate OSINT research, security analysis, and lawful intelligence gathering only. Users are responsible for complying with all applicable laws and regulations. The developers assume no liability for misuse.

<div align="center">
  <strong>Built with ❤️ for the Tech Community</strong>
  <br/>
  <sub>Star ⭐ this repo if you find it useful!</sub>
</div>