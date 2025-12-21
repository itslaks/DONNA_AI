"""
performance_monitor.py
Performance monitoring and metrics collection.
Tracks search performance, timing, and resource usage.
"""

import time
import threading
from collections import defaultdict
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class PerformanceMetrics:
    """Performance metrics for a single operation."""
    operation: str
    start_time: float
    end_time: Optional[float] = None
    duration: Optional[float] = None
    success: bool = True
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def finish(self, success: bool = True, error: Optional[str] = None):
        """Mark operation as finished."""
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time
        self.success = success
        self.error = error


class PerformanceMonitor:
    """Thread-safe performance monitor."""
    
    def __init__(self):
        self.metrics: List[PerformanceMetrics] = []
        self.active_operations: Dict[str, PerformanceMetrics] = {}
        self.lock = threading.RLock()
        self.stats = defaultdict(lambda: {
            'count': 0,
            'total_time': 0.0,
            'success_count': 0,
            'error_count': 0,
            'min_time': float('inf'),
            'max_time': 0.0
        })
    
    def start_operation(self, operation: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Start tracking an operation. Returns operation ID."""
        with self.lock:
            op_id = f"{operation}_{time.time()}_{len(self.active_operations)}"
            metric = PerformanceMetrics(
                operation=operation,
                start_time=time.time(),
                metadata=metadata or {}
            )
            self.active_operations[op_id] = metric
            return op_id
    
    def finish_operation(self, op_id: str, success: bool = True, error: Optional[str] = None):
        """Finish tracking an operation."""
        with self.lock:
            if op_id in self.active_operations:
                metric = self.active_operations.pop(op_id)
                metric.finish(success, error)
                self.metrics.append(metric)
                
                # Update statistics
                stats = self.stats[metric.operation]
                stats['count'] += 1
                stats['total_time'] += metric.duration or 0
                if success:
                    stats['success_count'] += 1
                else:
                    stats['error_count'] += 1
                stats['min_time'] = min(stats['min_time'], metric.duration or 0)
                stats['max_time'] = max(stats['max_time'], metric.duration or 0)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        with self.lock:
            result = {}
            for operation, stats in self.stats.items():
                if stats['count'] > 0:
                    result[operation] = {
                        'count': stats['count'],
                        'avg_time': stats['total_time'] / stats['count'],
                        'min_time': stats['min_time'] if stats['min_time'] != float('inf') else 0,
                        'max_time': stats['max_time'],
                        'success_rate': stats['success_count'] / stats['count'] if stats['count'] > 0 else 0,
                        'error_rate': stats['error_count'] / stats['count'] if stats['count'] > 0 else 0
                    }
            return result
    
    def get_recent_metrics(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent metrics."""
        with self.lock:
            recent = self.metrics[-limit:]
            return [{
                'operation': m.operation,
                'duration': m.duration,
                'success': m.success,
                'error': m.error,
                'metadata': m.metadata,
                'timestamp': datetime.fromtimestamp(m.start_time).isoformat()
            } for m in recent]
    
    def clear(self):
        """Clear all metrics."""
        with self.lock:
            self.metrics.clear()
            self.active_operations.clear()
            self.stats.clear()


# Global performance monitor instance
_performance_monitor = PerformanceMonitor()


def get_performance_monitor() -> PerformanceMonitor:
    """Get global performance monitor instance."""
    return _performance_monitor


def track_operation(operation: str, metadata: Optional[Dict[str, Any]] = None):
    """Context manager for tracking operations."""
    class OperationTracker:
        def __init__(self, op: str, meta: Optional[Dict[str, Any]]):
            self.op = op
            self.meta = meta
            self.op_id = None
        
        def __enter__(self):
            self.op_id = _performance_monitor.start_operation(self.op, self.meta)
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            success = exc_type is None
            error = str(exc_val) if exc_val else None
            _performance_monitor.finish_operation(self.op_id, success, error)
            return False
    
    return OperationTracker(operation, metadata)

