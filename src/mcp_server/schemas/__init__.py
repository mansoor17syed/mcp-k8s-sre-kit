"""
Pydantic schemas for MCP tool inputs and outputs.

This module defines all the data models used for MCP tool communication,
including input validation, output serialization, and error handling.
"""

from .base import BaseSchema, ErrorResponse, SuccessResponse
from .k8s import (
    PodInfo,
    PodLogsRequest,
    PodLogsResponse,
    DeploymentInfo,
    EventInfo,
    PodsRequest,
    PodsResponse,
    DeploymentRequest,
    DeploymentResponse,
    EventsRequest,
    EventsResponse,
)
from .prometheus import (
    PromQLRequest,
    PromQLResponse,
    PromQLRangeRequest,
    PromQLRangeResponse,
)
from .grafana import (
    GrafanaLinkRequest,
    GrafanaLinkResponse,
)
from .mcp import (
    MCPTool,
    MCPToolCall,
    MCPToolResult,
    MCPToolCatalog,
)

__all__ = [
    # Base schemas
    "BaseSchema",
    "ErrorResponse", 
    "SuccessResponse",
    
    # Kubernetes schemas
    "PodInfo",
    "PodLogsRequest",
    "PodLogsResponse", 
    "DeploymentInfo",
    "EventInfo",
    "PodsRequest",
    "PodsResponse",
    "DeploymentRequest",
    "DeploymentResponse",
    "EventsRequest",
    "EventsResponse",
    
    # Prometheus schemas
    "PromQLRequest",
    "PromQLResponse",
    "PromQLRangeRequest", 
    "PromQLRangeResponse",
    
    # Grafana schemas
    "GrafanaLinkRequest",
    "GrafanaLinkResponse",
    
    # MCP schemas
    "MCPTool",
    "MCPToolCall",
    "MCPToolResult",
    "MCPToolCatalog",
]
