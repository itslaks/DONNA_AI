#!/bin/bash

# DONNA AI - macOS Shutdown Script
# Stops all background services (Redis, Tor, Worker)
# Flask application (python app.py) must be stopped manually

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

REDIS_PORT=6379
TOR_SOCKS_PORT=9050

echo -e "${RED}========================================================================"
echo "                    DONNA AI - Stopping Services"
echo "========================================================================${NC}"
echo

# ========================================================================
# Stop Redis
# ========================================================================
echo "[1/3] Stopping Redis..."
if lsof -Pi :$REDIS_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    if brew services list 2>/dev/null | grep -q redis; then
        brew services stop redis 2>/dev/null || true
        echo -e "${GREEN}[OK]${NC} Redis service stopped (Homebrew)"
    else
        pkill -f "redis-server.*$REDIS_PORT" 2>/dev/null || true
        echo -e "${GREEN}[OK]${NC} Redis stopped"
    fi
else
    echo -e "${YELLOW}[INFO]${NC} Redis was not running"
fi
echo

# ========================================================================
# Stop Tor
# ========================================================================
echo "[2/3] Stopping Tor..."
if lsof -Pi :$TOR_SOCKS_PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
    if brew services list 2>/dev/null | grep -q tor; then
        brew services stop tor 2>/dev/null || true
        echo -e "${GREEN}[OK]${NC} Tor service stopped (Homebrew)"
    else
        pkill -f "tor.*$TOR_SOCKS_PORT" 2>/dev/null || true
        echo -e "${GREEN}[OK]${NC} Tor stopped"
    fi
else
    echo -e "${YELLOW}[INFO]${NC} Tor was not running"
fi
echo

# ========================================================================
# Stop RQ Worker
# ========================================================================
echo "[3/3] Stopping RQ Worker..."
if pgrep -f "python.*worker.py" > /dev/null; then
    pkill -f "python.*worker.py" 2>/dev/null || true
    sleep 1
    if pgrep -f "python.*worker.py" > /dev/null; then
        pkill -9 -f "python.*worker.py" 2>/dev/null || true
    fi
    echo -e "${GREEN}[OK]${NC} RQ Worker stopped"
else
    echo -e "${YELLOW}[INFO]${NC} RQ Worker was not running"
fi
echo

echo -e "${BLUE}========================================================================"
echo "                    ALL SERVICES STOPPED"
echo "========================================================================${NC}"
echo
echo "Note: Flask application (python app.py) must be stopped manually"
echo "      Press Ctrl+C in the Flask terminal window"
echo

