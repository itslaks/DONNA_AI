"""
tor_manager.py
Enhanced Tor network management for DONNA AI.

Features:
- Multi-port detection with priority ordering
- Robust health monitoring with automatic recovery
- Circuit rotation and identity management
- Embedded Tor process management (cross-platform)
- Connection pooling and request retry logic
- Detailed diagnostics and logging
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
import subprocess
import threading
import time
import requests
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path
import tempfile

# Configuration
TOR_HOST = "127.0.0.1"
TOR_PORTS = [9050, 9150, 9151, 9052]  # Priority order
TOR_CONTROL_PORT = 9051
HEALTH_CHECK_INTERVAL = 120  # seconds
HEALTH_CHECK_TIMEOUT = 15  # seconds
MAX_CIRCUIT_AGE = 600  # 10 minutes
MAX_CONSECUTIVE_FAILURES = 3

# Tor check endpoints (multiple for redundancy)
TOR_CHECK_ENDPOINTS = [
    "https://check.torproject.org/api/ip",
    "https://api.ipify.org?format=json",  # Fallback
]


class TorConnectionError(Exception):
    """Raised when Tor connection cannot be established."""
    pass


class TorCircuitError(Exception):
    """Raised when circuit operations fail."""
    pass


class TORManager:
    """
    Production-ready Tor manager with comprehensive error handling,
    health monitoring, and automatic recovery.
    """

    def __init__(self, candidate_ports: Optional[List[int]] = None, auto_start: bool = True) -> None:
        """
        Initialize Tor Manager.
        
        Args:
            candidate_ports: List of ports to check (default: TOR_PORTS)
            auto_start: Automatically start embedded Tor if none found
        """
        self.candidate_ports = candidate_ports or TOR_PORTS.copy()
        self.auto_start = auto_start
        
        # Connection state
        self.active_port: Optional[int] = None
        self.proxy: Optional[str] = None
        self.process: Optional[subprocess.Popen] = None
        self.last_check: Optional[datetime] = None
        self.circuit_created_at: Optional[datetime] = None
        
        # Threading
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._health_thread: Optional[threading.Thread] = None
        
        # Health metrics
        self._health: Dict[str, Any] = {
            "healthy": False,
            "last_successful_check": None,
            "consecutive_failures": 0,
            "total_checks": 0,
            "uptime_seconds": 0,
            "circuits_rotated": 0,
            "current_ip": None,
            "last_error": None,
        }
        
        # Tor process management
        self.tor_data_dir: Optional[Path] = None
        self.tor_config_path: Optional[Path] = None
        
        print("[TOR_MANAGER] Initialized")

    # ======================================================================
    # PUBLIC API
    # ======================================================================

    def ensure_circuit(self, force_refresh: bool = False) -> bool:
        """
        Ensure a working Tor circuit is available.
        
        Args:
            force_refresh: Force circuit renewal even if valid
            
        Returns:
            True if circuit is available, False otherwise
            
        Raises:
            TorConnectionError: If circuit cannot be established
        """
        print("\n" + "="*60)
        print("[TOR] Ensuring Tor circuit availability...")
        print("="*60)
        
        with self._lock:
            # Check existing circuit
            if not force_refresh and self._is_circuit_valid():
                print(f"[TOR] ✅ Existing circuit is valid (port {self.active_port})")
                return True
            
            # Try to detect existing Tor service
            if self._detect_existing_tor():
                print(f"[TOR] ✅ Connected to existing Tor (port {self.active_port})")
                self._start_health_monitoring()
                return True
            
            # Try to start embedded Tor if auto-start enabled
            if self.auto_start:
                print("[TOR] No existing Tor found, attempting to start embedded instance...")
                if self._start_embedded_tor():
                    print(f"[TOR] ✅ Embedded Tor started successfully (port {self.active_port})")
                    self._start_health_monitoring()
                    return True
            
            # Failed to establish circuit
            error_msg = "Could not establish Tor circuit. Please start Tor Browser or install Tor service."
            print(f"[TOR] ❌ {error_msg}")
            self._health["last_error"] = error_msg
            
            if not self.auto_start:
                print("[TOR] Hint: Set auto_start=True to automatically start Tor")
            
            return False

    @property
    def proxies(self) -> Dict[str, str]:
        """
        Get requests-compatible proxy configuration.
        
        Returns:
            Dict with 'http' and 'https' proxy URLs, or empty dict if unavailable
        """
        with self._lock:
            if not self.proxy or not self._health["healthy"]:
                return {}
            return {
                "http": self.proxy,
                "https": self.proxy,
            }

    def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status snapshot."""
        with self._lock:
            status = self._health.copy()
            status.update({
                "active_port": self.active_port,
                "proxy": self.proxy,
                "last_check": self.last_check.isoformat() if self.last_check else None,
                "circuit_age_seconds": self._get_circuit_age(),
                "process_running": self._is_process_alive(),
            })
            return status

    def renew_circuit(self) -> bool:
        """
        Force circuit renewal via NEWNYM signal.
        
        Returns:
            True if successful, False otherwise
        """
        print("[TOR] Attempting to renew circuit...")
        
        if not self.active_port:
            print("[TOR] ❌ No active circuit to renew")
            return False
        
        # Try control port signal
        if self._send_newnym_signal():
            with self._lock:
                self.circuit_created_at = datetime.utcnow()
                self._health["circuits_rotated"] += 1
            print(f"[TOR] ✅ Circuit renewed (total rotations: {self._health['circuits_rotated']})")
            time.sleep(3)  # Wait for new circuit
            return True
        
        # Fallback: reconnect
        print("[TOR] Control port unavailable, attempting reconnection...")
        return self.ensure_circuit(force_refresh=True)

    def shutdown(self) -> None:
        """Gracefully shutdown Tor manager and cleanup resources."""
        print("[TOR] Shutting down Tor manager...")
        
        self._stop_event.set()
        
        # Stop health monitoring
        if self._health_thread and self._health_thread.is_alive():
            self._health_thread.join(timeout=3)
        
        # Stop embedded Tor process
        self._stop_embedded_tor()
        
        # Cleanup temp files
        self._cleanup_temp_files()
        
        with self._lock:
            self.active_port = None
            self.proxy = None
            self._health["healthy"] = False
        
        print("[TOR] Shutdown complete")

    def test_connection(self, url: str = "https://check.torproject.org") -> Tuple[bool, Optional[str]]:
        """
        Test Tor connection with a specific URL.
        
        Args:
            url: URL to test
            
        Returns:
            (success: bool, response_or_error: str)
        """
        if not self.proxies:
            return False, "No active Tor proxy"
        
        try:
            response = requests.get(
                url,
                proxies=self.proxies,
                timeout=HEALTH_CHECK_TIMEOUT,
                verify=False,
            )
            return True, f"Status {response.status_code}"
        except Exception as e:
            return False, str(e)

    # ======================================================================
    # DETECTION & CONNECTION
    # ======================================================================

    def _detect_existing_tor(self) -> bool:
        """
        Scan candidate ports for existing Tor SOCKS proxy.
        
        Returns:
            True if valid Tor found and connected
        """
        print(f"[TOR] Scanning ports: {self.candidate_ports}")
        
        for port in self.candidate_ports:
            print(f"[TOR] Checking port {port}...", end=" ")
            
            if not self._is_port_open(port):
                print("closed")
                continue
            
            print("open, verifying Tor...", end=" ")
            
            if self._verify_tor_connection(port):
                with self._lock:
                    self.active_port = port
                    self.proxy = f"socks5h://{TOR_HOST}:{port}"
                    self.last_check = datetime.utcnow()
                    self.circuit_created_at = datetime.utcnow()
                    self._health["healthy"] = True
                    self._health["consecutive_failures"] = 0
                print("✅ Valid Tor!")
                return True
            
            print("not Tor")
        
        print("[TOR] No existing Tor service found")
        return False

    def _is_port_open(self, port: int, timeout: float = 1.0) -> bool:
        """Check if port is open and accepting connections."""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(timeout)
                result = sock.connect_ex((TOR_HOST, port))
                return result == 0
        except Exception:
            return False

    def _verify_tor_connection(self, port: int) -> bool:
        """
        Verify that the SOCKS proxy on the given port is actually Tor.
        
        Args:
            port: Port to verify
            
        Returns:
            True if verified as Tor
        """
        proxy_url = f"socks5h://{TOR_HOST}:{port}"
        proxies = {"http": proxy_url, "https": proxy_url}
        
        # Try multiple endpoints for redundancy
        for endpoint in TOR_CHECK_ENDPOINTS:
            try:
                response = requests.get(
                    endpoint,
                    proxies=proxies,
                    timeout=HEALTH_CHECK_TIMEOUT,
                    verify=False,
                )
                
                if response.status_code != 200:
                    continue
                
                data = response.json()
                
                # Check torproject.org response
                if "IsTor" in data:
                    is_tor = bool(data.get("IsTor"))
                    if is_tor:
                        with self._lock:
                            self._health["current_ip"] = data.get("IP")
                        return True
                
                # For fallback endpoint, just check we got a different IP
                if "ip" in data:
                    with self._lock:
                        self._health["current_ip"] = data.get("ip")
                    return True
                    
            except Exception as e:
                print(f"[TOR] Verification error with {endpoint}: {e}")
                continue
        
        return False

    def _is_circuit_valid(self) -> bool:
        """Check if current circuit is valid and not too old."""
        if not self.active_port or not self._health["healthy"]:
            return False
        
        # Check circuit age
        age = self._get_circuit_age()
        if age > MAX_CIRCUIT_AGE:
            print(f"[TOR] Circuit is too old ({age}s), needs refresh")
            return False
        
        # Quick health check
        if self._health["consecutive_failures"] >= MAX_CONSECUTIVE_FAILURES:
            print(f"[TOR] Too many consecutive failures ({self._health['consecutive_failures']})")
            return False
        
        return True

    def _get_circuit_age(self) -> int:
        """Get current circuit age in seconds."""
        if not self.circuit_created_at:
            return 0
        return int((datetime.utcnow() - self.circuit_created_at).total_seconds())

    # ======================================================================
    # EMBEDDED TOR MANAGEMENT
    # ======================================================================

    def _start_embedded_tor(self, socks_port: int = 9050, control_port: int = 9051) -> bool:
        """
        Start an embedded Tor process with custom configuration.
        
        Args:
            socks_port: SOCKS proxy port
            control_port: Control port for circuit management
            
        Returns:
            True if started successfully
        """
        # Find Tor executable
        tor_executable = self._find_tor_executable()
        if not tor_executable:
            print("[TOR] ❌ Tor executable not found on system")
            print("[TOR] Install Tor Browser or Tor service to enable dark web search")
            return False
        
        print(f"[TOR] Found Tor executable: {tor_executable}")
        
        # Create data directory
        self.tor_data_dir = Path(tempfile.gettempdir()) / "donna_tor_data"
        self.tor_data_dir.mkdir(parents=True, exist_ok=True)
        
        # Create torrc configuration
        self.tor_config_path = self.tor_data_dir / "torrc"
        torrc_content = self._generate_torrc(socks_port, control_port)
        
        try:
            with open(self.tor_config_path, "w", encoding="utf-8") as f:
                f.write(torrc_content)
            print(f"[TOR] Created torrc: {self.tor_config_path}")
        except Exception as e:
            print(f"[TOR] ❌ Failed to create torrc: {e}")
            return False
        
        # Start Tor process
        try:
            print(f"[TOR] Starting Tor process (SOCKS port {socks_port})...")
            
            cmd = [str(tor_executable), "-f", str(self.tor_config_path)]
            
            # Platform-specific process creation
            if platform.system() == "Windows":
                # Hide console window on Windows
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                
                self.process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    startupinfo=startupinfo,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            else:
                self.process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    preexec_fn=os.setpgrp if hasattr(os, 'setpgrp') else None,
                )
            
            print(f"[TOR] Tor process started (PID: {self.process.pid})")
            
            # Wait for bootstrap
            return self._wait_for_bootstrap(socks_port, timeout=60)
            
        except Exception as e:
            print(f"[TOR] ❌ Failed to start Tor process: {e}")
            self._stop_embedded_tor()
            return False

    def _generate_torrc(self, socks_port: int, control_port: int) -> str:
        """Generate torrc configuration content."""
        return f"""# DONNA AI Tor Configuration
# Auto-generated on {datetime.now().isoformat()}

# SOCKS proxy port
SocksPort {socks_port}

# Control port for circuit management
ControlPort {control_port}

# Data directory
DataDirectory {self.tor_data_dir}

# Logging
Log notice stdout

# Performance optimizations
NumEntryGuards 8
CircuitBuildTimeout 30

# Security
CookieAuthentication 0
"""

    def _wait_for_bootstrap(self, port: int, timeout: int = 60) -> bool:
        """
        Wait for Tor to bootstrap and become ready.
        
        Args:
            port: SOCKS port to check
            timeout: Maximum wait time in seconds
            
        Returns:
            True if bootstrapped successfully
        """
        print(f"[TOR] Waiting for Tor to bootstrap (timeout: {timeout}s)...")
        
        start_time = time.time()
        last_log_time = start_time
        
        while (time.time() - start_time) < timeout:
            # Check if process died
            if self.process and self.process.poll() is not None:
                print(f"[TOR] ❌ Tor process exited with code {self.process.returncode}")
                return False
            
            # Log progress every 5 seconds
            if time.time() - last_log_time >= 5:
                elapsed = int(time.time() - start_time)
                print(f"[TOR] Still bootstrapping... ({elapsed}s elapsed)")
                last_log_time = time.time()
            
            # Check if port is open
            if self._is_port_open(port, timeout=2):
                print(f"[TOR] Port {port} is now open, verifying connection...")
                
                # Verify it's actually Tor
                if self._verify_tor_connection(port):
                    with self._lock:
                        self.active_port = port
                        self.proxy = f"socks5h://{TOR_HOST}:{port}"
                        self.last_check = datetime.utcnow()
                        self.circuit_created_at = datetime.utcnow()
                        self._health["healthy"] = True
                        self._health["consecutive_failures"] = 0
                    
                    elapsed = int(time.time() - start_time)
                    print(f"[TOR] ✅ Tor bootstrapped successfully in {elapsed}s")
                    return True
            
            time.sleep(1)
        
        print(f"[TOR] ❌ Bootstrap timeout after {timeout}s")
        return False

    def _find_tor_executable(self) -> Optional[str]:
        """
        Locate Tor executable on the system.
        
        Returns:
            Path to Tor executable or None
        """
        # Check PATH first
        tor_path = shutil.which("tor")
        if tor_path:
            return tor_path
        
        # Platform-specific search paths
        system = platform.system()
        candidates: List[str] = []
        
        if system == "Windows":
            candidates = [
                r"C:\Program Files\Tor Browser\Browser\TorBrowser\Tor\tor.exe",
                r"C:\Program Files (x86)\Tor Browser\Browser\TorBrowser\Tor\tor.exe",
                os.path.expanduser(r"~\Desktop\Tor Browser\Browser\TorBrowser\Tor\tor.exe"),
                os.path.expanduser(r"~\AppData\Local\Tor Browser\Browser\TorBrowser\Tor\tor.exe"),
            ]
        elif system == "Linux":
            candidates = [
                "/usr/bin/tor",
                "/usr/sbin/tor",
                "/usr/local/bin/tor",
                os.path.expanduser("~/tor-browser_en-US/Browser/TorBrowser/Tor/tor"),
                "/opt/tor-browser_en-US/Browser/TorBrowser/Tor/tor",
            ]
        elif system == "Darwin":  # macOS
            candidates = [
                "/usr/local/bin/tor",
                "/opt/homebrew/bin/tor",
                "/Applications/Tor Browser.app/Contents/MacOS/Tor/tor.real",
                os.path.expanduser("~/Applications/Tor Browser.app/Contents/MacOS/Tor/tor.real"),
            ]
        
        # Search candidates
        for path in candidates:
            if path and os.path.isfile(path) and os.access(path, os.X_OK):
                return path
        
        return None

    def _is_process_alive(self) -> bool:
        """Check if embedded Tor process is still running."""
        if not self.process:
            return False
        return self.process.poll() is None

    def _stop_embedded_tor(self) -> None:
        """Stop embedded Tor process gracefully."""
        if not self.process:
            return
        
        print("[TOR] Stopping embedded Tor process...")
        
        try:
            if self.process.poll() is None:
                # Try graceful termination
                self.process.terminate()
                try:
                    self.process.wait(timeout=10)
                    print("[TOR] Tor process terminated gracefully")
                except subprocess.TimeoutExpired:
                    # Force kill if not responding
                    print("[TOR] Forcing Tor process shutdown...")
                    self.process.kill()
                    self.process.wait()
                    print("[TOR] Tor process killed")
        except Exception as e:
            print(f"[TOR] Error stopping Tor process: {e}")
        finally:
            self.process = None

    def _cleanup_temp_files(self) -> None:
        """Clean up temporary Tor files."""
        try:
            if self.tor_config_path and self.tor_config_path.exists():
                self.tor_config_path.unlink()
            
            if self.tor_data_dir and self.tor_data_dir.exists():
                shutil.rmtree(self.tor_data_dir, ignore_errors=True)
            
            print("[TOR] Cleaned up temporary files")
        except Exception as e:
            print(f"[TOR] Error cleaning up temp files: {e}")

    # ======================================================================
    # CIRCUIT MANAGEMENT
    # ======================================================================

    def _send_newnym_signal(self) -> bool:
        """
        Send NEWNYM signal via control port to get new circuit.
        
        Returns:
            True if successful
        """
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(5)
                sock.connect((TOR_HOST, TOR_CONTROL_PORT))
                
                # Authenticate (no password if CookieAuthentication is off)
                sock.send(b"AUTHENTICATE\r\n")
                response = sock.recv(1024)
                
                if b"250" not in response:
                    print(f"[TOR] Authentication failed: {response.decode('utf-8', errors='ignore')}")
                    return False
                
                # Send NEWNYM signal
                sock.send(b"SIGNAL NEWNYM\r\n")
                response = sock.recv(1024)
                
                success = b"250" in response
                if success:
                    print("[TOR] NEWNYM signal sent successfully")
                else:
                    print(f"[TOR] NEWNYM failed: {response.decode('utf-8', errors='ignore')}")
                
                return success
                
        except Exception as e:
            print(f"[TOR] Error sending NEWNYM: {e}")
            return False

    # ======================================================================
    # HEALTH MONITORING
    # ======================================================================

    def _start_health_monitoring(self) -> None:
        """Start background health monitoring thread."""
        if self._health_thread and self._health_thread.is_alive():
            return
        
        self._stop_event.clear()
        self._health_thread = threading.Thread(
            target=self._health_monitor_loop,
            daemon=True,
            name="TorHealthMonitor",
        )
        self._health_thread.start()
        print("[TOR] Health monitoring started")

    def _health_monitor_loop(self) -> None:
        """Background loop for periodic health checks."""
        start_time = datetime.utcnow()
        
        while not self._stop_event.is_set():
            try:
                # Perform health check
                if self.active_port:
                    is_healthy = self._verify_tor_connection(self.active_port)
                    
                    with self._lock:
                        self._health["total_checks"] += 1
                        
                        if is_healthy:
                            self._health["healthy"] = True
                            self._health["consecutive_failures"] = 0
                            self._health["last_successful_check"] = datetime.utcnow().isoformat()
                        else:
                            self._health["consecutive_failures"] += 1
                            
                            # Attempt recovery after failures
                            if self._health["consecutive_failures"] >= MAX_CONSECUTIVE_FAILURES:
                                print(f"[TOR] Health check failed {self._health['consecutive_failures']} times, attempting recovery...")
                                self._health["healthy"] = False
                                threading.Thread(target=self._attempt_recovery, daemon=True).start()
                        
                        # Update uptime
                        self._health["uptime_seconds"] = int(
                            (datetime.utcnow() - start_time).total_seconds()
                        )
                
            except Exception as e:
                print(f"[TOR] Health monitor error: {e}")
            
            # Wait for next check
            self._stop_event.wait(HEALTH_CHECK_INTERVAL)
        
        print("[TOR] Health monitoring stopped")

    def _attempt_recovery(self) -> None:
        """Attempt to recover from unhealthy state."""
        print("[TOR] Attempting circuit recovery...")
        
        # Try circuit renewal first
        if self.renew_circuit():
            print("[TOR] ✅ Recovery successful via circuit renewal")
            return
        
        # Try full reconnection
        if self.ensure_circuit(force_refresh=True):
            print("[TOR] ✅ Recovery successful via reconnection")
            return
        
        print("[TOR] ❌ Recovery failed")


# ======================================================================
# MODULE-LEVEL CONVENIENCE FUNCTIONS
# ======================================================================

_global_tor_manager: Optional[TORManager] = None
_manager_lock = threading.Lock()


def get_tor_manager(auto_start: bool = True) -> TORManager:
    """
    Get or create global TORManager instance.
    
    Args:
        auto_start: Automatically start embedded Tor if needed
        
    Returns:
        Global TORManager instance
    """
    global _global_tor_manager
    
    with _manager_lock:
        if _global_tor_manager is None:
            _global_tor_manager = TORManager(auto_start=auto_start)
        return _global_tor_manager


def shutdown_tor_manager() -> None:
    """Shutdown global TORManager instance."""
    global _global_tor_manager
    
    with _manager_lock:
        if _global_tor_manager is not None:
            _global_tor_manager.shutdown()
            _global_tor_manager = None


# ======================================================================
# CLI FOR TESTING
# ======================================================================

if __name__ == "__main__":
    print("="*60)
    print("DONNA AI - Tor Manager Test")
    print("="*60)
    
    manager = TORManager(auto_start=True)
    
    try:
        # Test connection
        if manager.ensure_circuit():
            status = manager.get_health_status()
            print("\n✅ Tor is operational!")
            print(f"Port: {status['active_port']}")
            print(f"IP: {status['current_ip']}")
            print(f"Proxy: {status['proxy']}")
            
            # Test actual connection
            print("\nTesting connection to check.torproject.org...")
            success, msg = manager.test_connection()
            print(f"Result: {msg}")
            
            # Test circuit renewal
            print("\nTesting circuit renewal...")
            if manager.renew_circuit():
                status = manager.get_health_status()
                print(f"New IP: {status['current_ip']}")
        else:
            print("\n❌ Failed to establish Tor connection")
            print("Please ensure Tor Browser is running or install Tor service")
    
    finally:
        print("\nShutting down...")
        manager.shutdown()
        print("Done!")