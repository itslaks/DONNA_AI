"""
Tor network management for DONNA AI.

Capabilities:
- Discover and validate existing Tor SOCKS proxies
- Optionally start an embedded Tor process (best-effort)
- Maintain lightweight health information
- Provide a simple `ensure_circuit()` API for callers
"""

from __future__ import annotations

import os
import platform
import shutil
import socket
import subprocess
import threading
import time
from datetime import datetime
from typing import Any, Dict, Optional

import requests

TOR_HOST = "127.0.0.1"
TOR_PORTS = (9050, 9150, 9051, 9052)
TOR_CONTROL_PORT = 9051
HEALTH_INTERVAL_SECONDS = 300


class TORManager:
    """High-level Tor manager with circuit assurance and health tracking."""

    def __init__(self, candidate_ports: Optional[list[int]] = None) -> None:
        self.candidate_ports = candidate_ports or list(TOR_PORTS)
        self.active_port: Optional[int] = None
        self.proxy: Optional[str] = None
        self.process: Optional[subprocess.Popen[Any]] = None
        self.last_check: Optional[datetime] = None

        self._lock = threading.Lock()
        self._stop_health = threading.Event()
        self._health_thread: Optional[threading.Thread] = None

        self._health: Dict[str, Any] = {
            "healthy": False,
            "last_successful_check": None,
            "consecutive_failures": 0,
            "uptime_seconds": 0,
            "circuits_rotated": 0,
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def ensure_circuit(self) -> None:
        """
        Ensure we have a usable Tor SOCKS proxy.

        - Prefer an already-running system Tor
        - Optionally attempt to start a local Tor process if none found
        """
        if self.active_port and self._check_tor_api(self.active_port):
            return

        if self.detect_existing_tor():
            return

        # Best-effort: try to start a local Tor instance
        self.start_embedded_tor()

    @property
    def proxies(self) -> Dict[str, str]:
        """Return a `requests`-compatible proxies mapping, or empty if Tor is not active."""
        if not self.proxy:
            return {}
        return {"http": self.proxy, "https": self.proxy}

    def get_health_status(self) -> Dict[str, Any]:
        """Snapshot of Tor health metrics for UI / diagnostics."""
        with self._lock:
            status = dict(self._health)
            status["active_port"] = self.active_port
            status["proxy"] = self.proxy
            status["last_check"] = self.last_check.isoformat() if self.last_check else None
        return status

    def renew_circuit(self) -> bool:
        """Attempt to rotate Tor circuit via control port NEWNYM."""
        if not self.active_port or TOR_CONTROL_PORT not in self.candidate_ports:
            return False

        try:
            control_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            control_socket.settimeout(5)
            control_socket.connect((TOR_HOST, TOR_CONTROL_PORT))
            control_socket.send(b"AUTHENTICATE\r\n")
            response = control_socket.recv(1024)
            if b"250" not in response:
                control_socket.close()
                return False

            control_socket.send(b"signal NEWNYM\r\n")
            response = control_socket.recv(1024)
            control_socket.close()

            if b"250" in response:
                with self._lock:
                    self._health["circuits_rotated"] += 1
                return True
        except Exception as exc:  # pragma: no cover - defensive
            print(f"[TOR] Circuit renewal failed: {exc}")
        return False

    def shutdown(self) -> None:
        """Stop health monitoring and any embedded Tor process."""
        self._stop_health_monitoring()
        self._stop_embedded_tor()

    # ------------------------------------------------------------------
    # Discovery & embedded Tor
    # ------------------------------------------------------------------

    def detect_existing_tor(self) -> bool:
        """Search for an already-running Tor SOCKS listener and validate it."""
        for port in self.candidate_ports:
            if self._is_port_open(port) and self._check_tor_api(port):
                with self._lock:
                    self.active_port = port
                    self.proxy = f"socks5h://{TOR_HOST}:{port}"
                    self.last_check = datetime.utcnow()
                self._start_health_monitoring()
                return True
        self._stop_health_monitoring()
        return False

    def start_embedded_tor(self, socks_port: int = 9050, control_port: int = 9051) -> bool:
        """
        Best-effort attempt to start a Tor process with its own torrc.
        """
        tor_exec = self._find_tor_executable()
        if not tor_exec:
            print("[TOR] Tor executable not found on system PATH")
            return False

        data_dir = os.path.join(os.getcwd(), "tor_data")
        os.makedirs(data_dir, exist_ok=True)

        torrc_path = os.path.join(os.getcwd(), "tor_donna_ai_rc")
        config = (
            f"SocksPort {socks_port}\n"
            f"ControlPort {control_port}\n"
            f"DataDirectory {data_dir}\n"
            "Log notice stdout\n"
        )
        try:
            with open(torrc_path, "w", encoding="utf-8") as f:
                f.write(config)
        except Exception as exc:
            print(f"[TOR] Failed to write torrc: {exc}")
            return False

        try:
            if platform.system() == "Windows":
                CREATE_NO_WINDOW = 0x08000000
                self.process = subprocess.Popen(
                    [tor_exec, "-f", torrc_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    creationflags=CREATE_NO_WINDOW,
                )
            else:
                self.process = subprocess.Popen(
                    [tor_exec, "-f", torrc_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )

            for _ in range(40):  # up to ~40s
                time.sleep(1)
                if self._is_port_open(socks_port) and self._check_tor_api(socks_port):
                    with self._lock:
                        self.active_port = socks_port
                        self.proxy = f"socks5h://{TOR_HOST}:{socks_port}"
                        self.last_check = datetime.utcnow()
                    self._start_health_monitoring()
                    return True

                if self.process and self.process.poll() is not None:
                    print(f"[TOR] Embedded Tor process exited with code {self.process.returncode}")
                    break

            print("[TOR] Embedded Tor failed to bootstrap within timeout")
        except Exception as exc:
            print(f"[TOR] Failed to start embedded Tor: {exc}")

        self._stop_embedded_tor()
        return False

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _is_port_open(self, port: int) -> bool:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(1.0)
                return sock.connect_ex((TOR_HOST, port)) == 0
        except Exception:
            return False

    def _check_tor_api(self, port: int) -> bool:
        """
        Confirm the SOCKS proxy at the given port is actually Tor.
        Uses check.torproject.org JSON API.
        """
        proxy_url = f"socks5h://{TOR_HOST}:{port}"
        try:
            resp = requests.get(
                "https://check.torproject.org/api/ip",
                proxies={"http": proxy_url, "https": proxy_url},
                timeout=10,
                verify=False,
            )
            if resp.status_code != 200:
                return False
            data = resp.json()
            is_tor = bool(data.get("IsTor"))
            with self._lock:
                self.last_check = datetime.utcnow()
                if is_tor:
                    self._health["healthy"] = True
                    self._health["last_successful_check"] = self.last_check.isoformat() + "Z"
                    self._health["consecutive_failures"] = 0
                else:
                    self._health["consecutive_failures"] += 1
            return is_tor
        except Exception:
            with self._lock:
                self._health["consecutive_failures"] += 1
            return False

    def _find_tor_executable(self) -> Optional[str]:
        """Locate a Tor executable on the current system."""
        tor_path = shutil.which("tor")
        if tor_path:
            return tor_path

        system = platform.system()
        candidates: list[str] = []
        if system == "Windows":
            candidates = [
                r"C:\Program Files\Tor Browser\Browser\Tor\tor.exe",
                r"C:\Program Files (x86)\Tor Browser\Browser\Tor\tor.exe",
                os.path.expanduser(r"~\Desktop\Tor Browser\Browser\Tor\tor.exe"),
            ]
        elif system == "Linux":
            candidates = [
                "/usr/bin/tor",
                "/usr/sbin/tor",
                "/usr/local/bin/tor",
                os.path.expanduser("~/tor-browser_en-US/Browser/TorBrowser/Tor/tor"),
            ]
        elif system == "Darwin":
            candidates = [
                "/usr/local/bin/tor",
                "/opt/homebrew/bin/tor",
                "/Applications/Tor Browser.app/Contents/MacOS/Tor/tor",
            ]

        for path in candidates:
            if path and os.path.exists(path):
                return path
        return None

    def _start_health_monitoring(self) -> None:
        if self._health_thread and self._health_thread.is_alive():
            return
        self._stop_health.clear()
        self._health_thread = threading.Thread(
            target=self._health_loop,
            daemon=True,
            name="DonnaTorHealth",
        )
        self._health_thread.start()

    def _stop_health_monitoring(self) -> None:
        self._stop_health.set()
        if self._health_thread and self._health_thread.is_alive():
            self._health_thread.join(timeout=2)

    def _health_loop(self) -> None:  # pragma: no cover - background
        start_time = datetime.utcnow()
        while not self._stop_health.is_set():
            if self.active_port:
                self._check_tor_api(self.active_port)
                with self._lock:
                    self._health["uptime_seconds"] = int((datetime.utcnow() - start_time).total_seconds())
            time.sleep(HEALTH_INTERVAL_SECONDS)

    def _stop_embedded_tor(self) -> None:
        try:
            if self.process:
                if self.process.poll() is None:
                    self.process.terminate()
                    try:
                        self.process.wait(timeout=5)
                    except Exception:
                        self.process.kill()
                self.process = None
        finally:
            with self._lock:
                self.active_port = None
                self.proxy = None


if __name__ == "__main__":  # Manual sanity check
    mgr = TORManager()
    mgr.ensure_circuit()
    print("Tor health:", mgr.get_health_status())
