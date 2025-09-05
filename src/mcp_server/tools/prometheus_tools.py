"""
Prometheus MCP tool implementations.

This module contains MCP tool implementations for Prometheus operations
including instant queries and range queries.
"""

import time
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx
from prometheus_client import Counter, Histogram

from ..schemas.mcp import MCPTool, MCPToolParameter
from ..schemas.prometheus import (
    PromQLRequest, PromQLResponse, PromQLResult,
    PromQLRangeRequest, PromQLRangeResponse, PromQLRangeResult,
)
from ..utils.logging import get_logger
from ..utils.metrics import record_prometheus_query
from ..config import get_settings

logger = get_logger(__name__)

# Get settings
settings = get_settings()

# Prometheus metrics
PROMETHEUS_QUERIES = Counter(
    'mcp_prometheus_queries_total',
    'Total number of Prometheus queries',
    ['query_type', 'status']
)

PROMETHEUS_QUERY_DURATION = Histogram(
    'mcp_prometheus_query_duration_seconds',
    'Prometheus query duration in seconds',
    ['query_type']
)


# PromQL Instant Tool
promql_instant_tool = MCPTool(
    name="promql_instant",
    description="Execute a Prometheus instant query",
    parameters=[
        MCPToolParameter(
            name="query",
            type="string",
            description="PromQL query string",
            required=True,
        ),
        MCPToolParameter(
            name="time",
            type="string",
            description="Query time in ISO format (optional, defaults to now)",
            required=False,
        ),
    ],
    returns="Prometheus instant query results with metrics and values",
    category="prometheus",
)


async def promql_instant_handler(arguments: Dict[str, Any]) -> PromQLResponse:
    """
    Handle promql_instant tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        PromQL instant query response
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = PromQLRequest(**arguments)
        
        # Prepare query parameters
        params = {
            'query': request.query,
        }
        
        if request.time:
            params['time'] = request.time.isoformat()
        
        # Execute query
        async with httpx.AsyncClient(timeout=settings.prometheus_timeout) as client:
            response = await client.get(
                f"{settings.prometheus_url}/api/v1/query",
                params=params
            )
            response.raise_for_status()
        
        # Parse response
        data = response.json()
        
        if data['status'] != 'success':
            raise ValueError(f"Prometheus query failed: {data.get('error', 'Unknown error')}")
        
        # Format results
        results = []
        for result in data['data']['result']:
            results.append(PromQLResult(
                metric=result['metric'],
                value=result['value'][1],  # Value is [timestamp, value]
                timestamp=result['value'][0]  # Timestamp
            ))
        
        # Record metrics
        duration = time.time() - start_time
        record_prometheus_query('instant', True, duration)
        PROMETHEUS_QUERIES.labels(query_type='instant', status='success').inc()
        PROMETHEUS_QUERY_DURATION.labels(query_type='instant').observe(duration)
        
        logger.info(
            "Executed PromQL instant query",
            query=request.query,
            result_count=len(results),
            duration=duration
        )
        
        return PromQLResponse(
            result_type=data['data']['resultType'],
            result=results,
            query=request.query,
            execution_time=duration,
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_prometheus_query('instant', False, duration)
        PROMETHEUS_QUERIES.labels(query_type='instant', status='error').inc()
        
        logger.error(f"Failed to execute PromQL instant query: {e}", exc_info=True)
        raise


# PromQL Range Tool
promql_range_tool = MCPTool(
    name="promql_range",
    description="Execute a Prometheus range query",
    parameters=[
        MCPToolParameter(
            name="query",
            type="string",
            description="PromQL query string",
            required=True,
        ),
        MCPToolParameter(
            name="start",
            type="string",
            description="Start time in ISO format",
            required=True,
        ),
        MCPToolParameter(
            name="end",
            type="string",
            description="End time in ISO format",
            required=True,
        ),
        MCPToolParameter(
            name="step",
            type="string",
            description="Query step size (e.g., '15s', '1m', '5m')",
            required=False,
            default="15s",
        ),
    ],
    returns="Prometheus range query results with time series data",
    category="prometheus",
)


async def promql_range_handler(arguments: Dict[str, Any]) -> PromQLRangeResponse:
    """
    Handle promql_range tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        PromQL range query response
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = PromQLRangeRequest(**arguments)
        
        # Prepare query parameters
        params = {
            'query': request.query,
            'start': request.start.isoformat(),
            'end': request.end.isoformat(),
            'step': request.step,
        }
        
        # Execute query
        async with httpx.AsyncClient(timeout=settings.prometheus_timeout) as client:
            response = await client.get(
                f"{settings.prometheus_url}/api/v1/query_range",
                params=params
            )
            response.raise_for_status()
        
        # Parse response
        data = response.json()
        
        if data['status'] != 'success':
            raise ValueError(f"Prometheus query failed: {data.get('error', 'Unknown error')}")
        
        # Format results
        results = []
        for result in data['data']['result']:
            results.append(PromQLRangeResult(
                metric=result['metric'],
                values=result['values']  # List of [timestamp, value] pairs
            ))
        
        # Record metrics
        duration = time.time() - start_time
        record_prometheus_query('range', True, duration)
        PROMETHEUS_QUERIES.labels(query_type='range', status='success').inc()
        PROMETHEUS_QUERY_DURATION.labels(query_type='range').observe(duration)
        
        logger.info(
            "Executed PromQL range query",
            query=request.query,
            start=request.start.isoformat(),
            end=request.end.isoformat(),
            step=request.step,
            result_count=len(results),
            duration=duration
        )
        
        return PromQLRangeResponse(
            result_type=data['data']['resultType'],
            result=results,
            query=request.query,
            start_time=request.start,
            end_time=request.end,
            step=request.step,
            execution_time=duration,
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_prometheus_query('range', False, duration)
        PROMETHEUS_QUERIES.labels(query_type='range', status='error').inc()
        
        logger.error(f"Failed to execute PromQL range query: {e}", exc_info=True)
        raise


# Common PromQL Queries
COMMON_QUERIES = {
    "http_error_rate": "sum(rate(http_requests_total{status=~\"5..\"}[5m])) by (service)",
    "http_latency_p95": "histogram_quantile(0.95, sum by (le, service)(rate(http_request_duration_seconds_bucket[5m])))",
    "container_restart_count": "increase(container_restart_count[1h]) by (pod, container)",
    "oom_kills": "increase(kube_pod_container_status_last_terminated_reason{reason=\"OOMKilled\"}[1h]) by (pod)",
    "cpu_usage": "rate(container_cpu_usage_seconds_total[5m])",
    "memory_usage": "container_memory_usage_bytes",
    "pod_status": "kube_pod_status_phase",
    "deployment_replicas": "kube_deployment_status_replicas",
    "hpa_metrics": "kube_horizontalpodautoscaler_status_current_replicas",
}


def get_common_query(query_name: str) -> Optional[str]:
    """
    Get a common PromQL query by name.
    
    Args:
        query_name: Name of the common query
        
    Returns:
        PromQL query string or None if not found
    """
    return COMMON_QUERIES.get(query_name)


def list_common_queries() -> Dict[str, str]:
    """
    List all available common queries.
    
    Returns:
        Dictionary of query names to descriptions
    """
    return {
        "http_error_rate": "HTTP 5xx error rate by service",
        "http_latency_p95": "HTTP 95th percentile latency by service",
        "container_restart_count": "Container restart count in the last hour",
        "oom_kills": "OOM kills in the last hour by pod",
        "cpu_usage": "CPU usage rate by container",
        "memory_usage": "Memory usage by container",
        "pod_status": "Pod status by phase",
        "deployment_replicas": "Deployment replica count",
        "hpa_metrics": "HPA current replica count",
    }
