import time
import psutil
from prometheus_client import Counter, Histogram, Gauge, Info
from typing import Dict, Optional


class MetricsCollector:
    """Custom metrics collector for application and system metrics"""
    
    def __init__(self):
        # HTTP metrics
        self.http_requests_total = Counter(
            'http_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status']
        )
        
        self.http_request_duration = Histogram(
            'http_request_duration_seconds',
            'HTTP request duration in seconds',
            ['method', 'endpoint']
        )
        
        # Application metrics
        self.active_users = Gauge(
            'active_users',
            'Number of active users'
        )
        
        self.queue_size = Gauge(
            'queue_size',
            'Current queue size',
            ['queue_name']
        )
        
        self.processing_time = Histogram(
            'processing_time_seconds',
            'Time to process items',
            ['operation']
        )
        
        # System metrics
        self.cpu_usage = Gauge('cpu_usage_percent', 'CPU usage percentage')
        self.memory_usage = Gauge('memory_usage_percent', 'Memory usage percentage')
        self.disk_usage = Gauge('disk_usage_percent', 'Disk usage percentage')
        
        # Application info
        self.app_info = Info('app_info', 'Application information')
        
        # Custom business metrics
        self.orders_processed = Counter(
            'orders_processed_total',
            'Total orders processed',
            ['status']
        )
        
        self.revenue = Counter(
            'revenue_total',
            'Total revenue',
            ['currency']
        )
    
    def record_http_request(self, method: str, endpoint: str, status: int, duration: float):
        """Record HTTP request metrics"""
        self.http_requests_total.labels(
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()
        
        self.http_request_duration.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    def update_system_metrics(self):
        """Update system resource metrics"""
        # CPU - non-blocking
        cpu_percent = psutil.cpu_percent(interval=None)
        self.cpu_usage.set(cpu_percent)
        
        # Memory
        memory = psutil.virtual_memory()
        self.memory_usage.set(memory.percent)
        
        # Disk
        disk = psutil.disk_usage('/')
        self.disk_usage.set(disk.percent)
    
    def set_active_users(self, count: int):
        """Update active users count"""
        self.active_users.set(count)
    
    def record_processing_time(self, operation: str, duration: float):
        """Record processing time for an operation"""
        self.processing_time.labels(operation=operation).observe(duration)
    
    def increment_orders(self, status: str = 'success'):
        """Increment order counter"""
        self.orders_processed.labels(status=status).inc()
    
    def add_revenue(self, amount: float, currency: str = 'USD'):
        """Add to revenue counter"""
        self.revenue.labels(currency=currency).inc(amount)


# Global collector instance
collector = MetricsCollector()
