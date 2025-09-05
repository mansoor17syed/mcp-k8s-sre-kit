"""
Metrics configuration for the K8s MCP Server.

This module provides Prometheus metrics setup and collection
for monitoring server performance and tool usage.
"""

from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    Info,
    CollectorRegistry,
    generate_latest,
    CONTENT_TYPE_LATEST,
)
import time
from typing import Dict, Any


# Create custom registry
REGISTRY = CollectorRegistry()

# Server metrics
SERVER_INFO = Info(
    'mcp_server_info',
    'MCP server information',
    registry=REGISTRY
)

SERVER_UPTIME = Gauge(
    'mcp_server_uptime_seconds',
    'Server uptime in seconds',
    registry=REGISTRY
)

# Request metrics
REQUEST_COUNT = Counter(
    'mcp_requests_total',
    'Total number of MCP requests',
    ['method', 'endpoint', 'status'],
    registry=REGISTRY
)

REQUEST_DURATION = Histogram(
    'mcp_request_duration_seconds',
    'MCP request duration in seconds',
    ['method', 'endpoint'],
    registry=REGISTRY
)

# Tool metrics
TOOL_CALL_COUNT = Counter(
    'mcp_tool_calls_total',
    'Total number of tool calls',
    ['tool_name', 'status'],
    registry=REGISTRY
)

TOOL_EXECUTION_TIME = Histogram(
    'mcp_tool_execution_seconds',
    'Tool execution time in seconds',
    ['tool_name'],
    registry=REGISTRY
)

# Kubernetes metrics
K8S_API_CALLS = Counter(
    'mcp_k8s_api_calls_total',
    'Total number of Kubernetes API calls',
    ['operation', 'resource', 'status'],
    registry=REGISTRY
)

K8S_API_DURATION = Histogram(
    'mcp_k8s_api_duration_seconds',
    'Kubernetes API call duration in seconds',
    ['operation', 'resource'],
    registry=REGISTRY
)

# Prometheus metrics
PROMETHEUS_QUERIES = Counter(
    'mcp_prometheus_queries_total',
    'Total number of Prometheus queries',
    ['query_type', 'status'],
    registry=REGISTRY
)

PROMETHEUS_QUERY_DURATION = Histogram(
    'mcp_prometheus_query_duration_seconds',
    'Prometheus query duration in seconds',
    ['query_type'],
    registry=REGISTRY
)

# Grafana metrics
GRAFANA_REQUESTS = Counter(
    'mcp_grafana_requests_total',
    'Total number of Grafana requests',
    ['operation', 'status'],
    registry=REGISTRY
)

GRAFANA_REQUEST_DURATION = Histogram(
    'mcp_grafana_request_duration_seconds',
    'Grafana request duration in seconds',
    ['operation'],
    registry=REGISTRY
)

# Error metrics
ERROR_COUNT = Counter(
    'mcp_errors_total',
    'Total number of errors',
    ['error_type', 'component'],
    registry=REGISTRY
)

# Cache metrics
CACHE_HITS = Counter(
    'mcp_cache_hits_total',
    'Total number of cache hits',
    ['cache_type'],
    registry=REGISTRY
)

CACHE_MISSES = Counter(
    'mcp_cache_misses_total',
    'Total number of cache misses',
    ['cache_type'],
    registry=REGISTRY
)

CACHE_SIZE = Gauge(
    'mcp_cache_size',
    'Current cache size',
    ['cache_type'],
    registry=REGISTRY
)


def setup_metrics(server_name: str = "k8s-mcp-server", server_version: str = "0.1.0"):
    """
    Setup Prometheus metrics.
    
    Args:
        server_name: Server name for info metric
        server_version: Server version for info metric
    """
    # Set server info
    SERVER_INFO.info({
        'name': server_name,
        'version': server_version,
        'python_version': '3.11+',
    })
    
    # Set initial uptime
    SERVER_UPTIME.set(0)


def update_uptime(uptime_seconds: float):
    """
    Update server uptime metric.
    
    Args:
        uptime_seconds: Current uptime in seconds
    """
    SERVER_UPTIME.set(uptime_seconds)


def record_request(method: str, endpoint: str, status_code: int, duration: float):
    """
    Record request metrics.
    
    Args:
        method: HTTP method
        endpoint: Request endpoint
        status_code: Response status code
        duration: Request duration in seconds
    """
    REQUEST_COUNT.labels(
        method=method,
        endpoint=endpoint,
        status=str(status_code)
    ).inc()
    
    REQUEST_DURATION.labels(
        method=method,
        endpoint=endpoint
    ).observe(duration)


def record_tool_call(tool_name: str, success: bool, duration: float):
    """
    Record tool call metrics.
    
    Args:
        tool_name: Name of the tool
        success: Whether the call was successful
        duration: Execution duration in seconds
    """
    status = "success" if success else "error"
    
    TOOL_CALL_COUNT.labels(
        tool_name=tool_name,
        status=status
    ).inc()
    
    TOOL_EXECUTION_TIME.labels(
        tool_name=tool_name
    ).observe(duration)


def record_k8s_api_call(operation: str, resource: str, success: bool, duration: float):
    """
    Record Kubernetes API call metrics.
    
    Args:
        operation: API operation (get, list, watch, etc.)
        resource: Resource type (pods, deployments, etc.)
        success: Whether the call was successful
        duration: Call duration in seconds
    """
    status = "success" if success else "error"
    
    K8S_API_CALLS.labels(
        operation=operation,
        resource=resource,
        status=status
    ).inc()
    
    K8S_API_DURATION.labels(
        operation=operation,
        resource=resource
    ).observe(duration)


def record_prometheus_query(query_type: str, success: bool, duration: float):
    """
    Record Prometheus query metrics.
    
    Args:
        query_type: Query type (instant, range)
        success: Whether the query was successful
        duration: Query duration in seconds
    """
    status = "success" if success else "error"
    
    PROMETHEUS_QUERIES.labels(
        query_type=query_type,
        status=status
    ).inc()
    
    PROMETHEUS_QUERY_DURATION.labels(
        query_type=query_type
    ).observe(duration)


def record_grafana_request(operation: str, success: bool, duration: float):
    """
    Record Grafana request metrics.
    
    Args:
        operation: Operation type (dashboard, panel, etc.)
        success: Whether the request was successful
        duration: Request duration in seconds
    """
    status = "success" if success else "error"
    
    GRAFANA_REQUESTS.labels(
        operation=operation,
        status=status
    ).inc()
    
    GRAFANA_REQUEST_DURATION.labels(
        operation=operation
    ).observe(duration)


def record_error(error_type: str, component: str):
    """
    Record error metrics.
    
    Args:
        error_type: Type of error
        component: Component where error occurred
    """
    ERROR_COUNT.labels(
        error_type=error_type,
        component=component
    ).inc()


def record_cache_hit(cache_type: str):
    """
    Record cache hit.
    
    Args:
        cache_type: Type of cache
    """
    CACHE_HITS.labels(cache_type=cache_type).inc()


def record_cache_miss(cache_type: str):
    """
    Record cache miss.
    
    Args:
        cache_type: Type of cache
    """
    CACHE_MISSES.labels(cache_type=cache_type).inc()


def update_cache_size(cache_type: str, size: int):
    """
    Update cache size.
    
    Args:
        cache_type: Type of cache
        size: Current cache size
    """
    CACHE_SIZE.labels(cache_type=cache_type).set(size)


def get_metrics() -> str:
    """
    Get Prometheus metrics in text format.
    
    Returns:
        Metrics in Prometheus text format
    """
    return generate_latest(REGISTRY)


def get_metrics_content_type() -> str:
    """
    Get content type for metrics endpoint.
    
    Returns:
        Content type for metrics
    """
    return CONTENT_TYPE_LATEST


class MetricsCollector:
    """Context manager for collecting metrics."""
    
    def __init__(self, metric_func, *args, **kwargs):
        self.metric_func = metric_func
        self.args = args
        self.kwargs = kwargs
        self.start_time = None
        self.success = False
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        self.success = exc_type is None
        
        # Call the metric function with success and duration
        self.metric_func(*self.args, success=self.success, duration=duration, **self.kwargs)
        
        return False  # Don't suppress exceptions
