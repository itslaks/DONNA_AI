"""
worker.py
Windows-compatible RQ worker script for DONNA AI.

This script configures RQ to work properly on Windows by:
1. Patching RQ's timeout mechanism to work on Windows
2. Using a Windows-compatible worker configuration
3. Setting up proper logging and error handling
"""

import sys
import os
import platform

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import RQ first
from rq import Worker, Queue, Connection, SimpleWorker

# Create Windows-compatible death penalty class (defined outside if block for global access)
class WindowsDeathPenalty:
    """No-op death penalty for Windows (signals don't work)."""
    def __init__(self, timeout, exception_class, job_id=None):
        self.timeout = timeout
        self.exception_class = exception_class
        self.job_id = job_id
    
    def setup_death_penalty(self):
        """No-op setup - Windows doesn't support SIGALRM."""
        pass
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        return False

# Patch RQ timeouts for Windows AFTER importing RQ
if platform.system() == 'Windows':
    import rq.timeouts
    
    # Monkey-patch the DeathPenalty class
    rq.timeouts.DeathPenalty = WindowsDeathPenalty
    
    print("✅ Patched RQ timeouts for Windows compatibility")

from redis import Redis
from python_files.config import Config

# Import tasks so they're registered
import python_files.tasks


def main():
    """Main entry point for the worker."""
    # Get config (Config is a class with class attributes)
    config = Config
    
    # Connect to Redis
    redis_conn = Redis.from_url(
        config.REDIS_URL,
        socket_connect_timeout=5
    )
    
    # Test connection
    try:
        redis_conn.ping()
        print(f"✅ Connected to Redis at {config.REDIS_URL}")
    except Exception as e:
        print(f"❌ Failed to connect to Redis: {e}")
        sys.exit(1)
    
    # Get queue name
    queue_name = config.RQ_QUEUE_NAME
    queue = Queue(name=queue_name, connection=redis_conn)
    
    print(f"🚀 Starting RQ worker for queue: {queue_name}")
    print(f"📋 Platform: {platform.system()}")
    
    # Start worker
    # On Windows, we need to disable forking and use threading instead
    with Connection(redis_conn):
        if platform.system() == 'Windows':
            # Use SimpleWorker which doesn't fork (Windows-compatible)
            worker = SimpleWorker([queue], connection=redis_conn)
            # Set death_penalty_class to our Windows-compatible version
            worker.death_penalty_class = WindowsDeathPenalty
        else:
            # On Unix systems, use regular Worker with forking
            worker = Worker([queue], connection=redis_conn)
        worker.work()


if __name__ == '__main__':
    main()

