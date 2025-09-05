"""
MCP tool implementations for the K8s MCP Server.

This package contains all the MCP tool implementations for Kubernetes,
Prometheus, and Grafana operations.
"""

from .k8s_tools import (
    get_pods_tool,
    get_pod_logs_tool,
    describe_deployment_tool,
    get_events_tool,
)
from .prometheus_tools import (
    promql_instant_tool,
    promql_range_tool,
)
from .grafana_tools import (
    grafana_link_tool,
)
from .diagnostic_tools import (
    why_slow_tool,
)

__all__ = [
    # Kubernetes tools
    "get_pods_tool",
    "get_pod_logs_tool", 
    "describe_deployment_tool",
    "get_events_tool",
    
    # Prometheus tools
    "promql_instant_tool",
    "promql_range_tool",
    
    # Grafana tools
    "grafana_link_tool",
    
    # Diagnostic tools
    "why_slow_tool",
]
