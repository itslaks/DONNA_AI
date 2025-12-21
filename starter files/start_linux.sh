#!/bin/bash

# DONNA AI - Linux Startup Script
# Auto-starts all background services (Redis, Tor, Worker)
# Flask application (python app.py) must be started manually

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

VENV_DIR="$PROJECT_DIR/venv"
LOG_DIR="$PROJECT_DIR/logs"
REDIS_PORT=6379
TOR_SOCKS_PORT=9050
TOR_CONTROL_PORT=9051

# Create necessary directories
mkdir -p "$LOG_DIR"

echo -e "${BLUE}========================================================================"
echo "                    DONNA AI - OSINT Platform"
echo "                      Linux Auto-Startup"
echo "========================================================================${NC}"
echo

# ========================================================================
# STEP 1: Activate Virtual Environment
# ========================================================================
echo "[1/4] Activating virtual environment..."
if [ -f "$VENV_DIR/bin/activate" ]; then
    source "$VENV_DIR/bin/activate"
    echo -e "${GREEN}[OK]${NC} Virtual environment activated"
else
    echo -e "${YELLOW}[INFO]${NC} Using system Python (no virtual environment)"
fi
echo

# ========================================================================
# STEP 2: Start Redis Server
# ========================================================================
echo "[2/4] Starting Redis server..."
if netstat -tuln 2>/dev/null | grep -q ":$REDIS_PORT " || ss -tuln 2>/dev/null | grep -q ":$REDIS_PORT "; then
    echo -e "${GREEN}[OK]${NC} Redis is already running on port $REDIS_PORT"
else
    if command -v redis-server &> /dev/null; then
        echo "[STARTING] Redis server..."
        redis-server --port $REDIS_PORT --dir "$LOG_DIR" > "$LOG_DIR/redis.log" 2>&1 &
        sleep 3
        
        if netstat -tuln 2>/dev/null | grep -q ":$REDIS_PORT " || ss -tuln 2>/dev/null | grep -q ":$REDIS_PORT "; then
            echo -e "${GREEN}[OK]${NC} Redis server started successfully"
        else
            echo -e "${YELLOW}[WARN]${NC} Redis may not have started properly"
        fi
    elif systemctl is-active --quiet redis; then
        echo -e "${GREEN}[OK]${NC} Redis service is running (systemd)"
    else
        echo -e "${YELLOW}[WARN]${NC} Redis not found - background jobs may be limited"
        echo "      Install Redis: sudo apt-get install redis-server (Ubuntu/Debian)"
        echo "                     sudo yum install redis (RHEL/CentOS)"
    fi
fi
echo

# ========================================================================
# STEP 3: Start Tor Service
# ========================================================================
echo "[3/4] Starting Tor service..."
if netstat -tuln 2>/dev/null | grep -q ":$TOR_SOCKS_PORT " || ss -tuln 2>/dev/null | grep -q ":$TOR_SOCKS_PORT "; then
    echo -e "${GREEN}[OK]${NC} Tor is already running on port $TOR_SOCKS_PORT"
else
    if command -v tor &> /dev/null; then
        echo "[STARTING] Tor service..."
        TOR_CONFIG=$(mktemp /tmp/donna_torrc.XXXXXX)
        cat > "$TOR_CONFIG" << EOF
SocksPort $TOR_SOCKS_PORT
ControlPort $TOR_CONTROL_PORT
DataDirectory /tmp/donna_tor_data
Log notice file $LOG_DIR/tor.log
EOF
        tor -f "$TOR_CONFIG" > "$LOG_DIR/tor_startup.log" 2>&1 &
        sleep 5
        
        if netstat -tuln 2>/dev/null | grep -q ":$TOR_SOCKS_PORT " || ss -tuln 2>/dev/null | grep -q ":$TOR_SOCKS_PORT "; then
            echo -e "${GREEN}[OK]${NC} Tor started successfully"
        else
            echo -e "${YELLOW}[WARN]${NC} Tor took too long to start - will use embedded Tor if needed"
        fi
    elif systemctl is-active --quiet tor; then
        echo -e "${GREEN}[OK]${NC} Tor service is running (systemd)"
    else
        echo -e "${YELLOW}[WARN]${NC} Tor not found - will use embedded Tor if available"
        echo "      Install Tor: sudo apt-get install tor (Ubuntu/Debian)"
        echo "                  sudo yum install tor (RHEL/CentOS)"
    fi
fi
echo

# ========================================================================
# STEP 4: Start RQ Worker
# ========================================================================
echo "[4/4] Starting RQ Worker..."
WORKER_PY="$PROJECT_DIR/python_files/worker.py"
if [ -f "$WORKER_PY" ]; then
    if [ -f "$VENV_DIR/bin/activate" ]; then
        source "$VENV_DIR/bin/activate"
    fi
    
    echo "[STARTING] RQ Worker in background..."
    nohup python "$WORKER_PY" > "$LOG_DIR/worker.log" 2>&1 &
    sleep 2
    
    if pgrep -f "python.*worker.py" > /dev/null; then
        echo -e "${GREEN}[OK]${NC} RQ Worker started in background"
    else
        echo -e "${YELLOW}[WARN]${NC} Worker may not have started - check $LOG_DIR/worker.log"
    fi
else
    echo -e "${YELLOW}[WARN]${NC} worker.py not found - background jobs may be limited"
fi
echo

# ========================================================================
# FINAL STATUS
# ========================================================================
echo -e "${BLUE}========================================================================"
echo "                    BACKGROUND SERVICES STARTED"
echo "========================================================================${NC}"
echo
echo "Services Status:"
if netstat -tuln 2>/dev/null | grep -q ":$REDIS_PORT " || ss -tuln 2>/dev/null | grep -q ":$REDIS_PORT "; then
    echo -e "  ${GREEN}[OK]${NC} Redis: Running on port $REDIS_PORT"
else
    echo -e "  ${YELLOW}[WARN]${NC} Redis: Not detected"
fi
if netstat -tuln 2>/dev/null | grep -q ":$TOR_SOCKS_PORT " || ss -tuln 2>/dev/null | grep -q ":$TOR_SOCKS_PORT "; then
    echo -e "  ${GREEN}[OK]${NC} Tor: Running on port $TOR_SOCKS_PORT"
else
    echo -e "  ${YELLOW}[INFO]${NC} Tor: Will use embedded Tor if needed"
fi
if pgrep -f "python.*worker.py" > /dev/null; then
    echo -e "  ${GREEN}[OK]${NC} RQ Worker: Running in background"
else
    echo -e "  ${YELLOW}[WARN]${NC} RQ Worker: Not detected"
fi
echo
echo -e "${BLUE}========================================================================"
echo "                    NEXT STEP: START FLASK MANUALLY"
echo "========================================================================${NC}"
echo
echo "All background services are running."
echo
echo "To start Flask application, run:"
echo "  python app.py"
echo
echo "Or if using virtual environment:"
echo "  source venv/bin/activate && python app.py"
echo
echo "Once Flask is running, access at: http://localhost:5000"
echo
echo "To stop all services, run: ./stop_linux.sh"
echo
echo "Logs available in: $LOG_DIR"
echo

