"""
MCP (Model Context Protocol) schemas.

This module defines Pydantic models for MCP protocol communication,
including tool definitions, tool calls, and responses.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator
from .base import BaseSchema


class MCPToolParameter(BaseSchema):
    """MCP tool parameter definition."""
    
    name: str = Field(description="Parameter name")
    type: str = Field(description="Parameter type")
    description: str = Field(description="Parameter description")
    required: bool = Field(default=False, description="Whether parameter is required")
    default: Optional[Any] = Field(default=None, description="Default value")
    enum: Optional[List[Any]] = Field(default=None, description="Allowed values")
    minimum: Optional[Union[int, float]] = Field(default=None, description="Minimum value")
    maximum: Optional[Union[int, float]] = Field(default=None, description="Maximum value")
    pattern: Optional[str] = Field(default=None, description="Regex pattern")
    
    @validator("type")
    def validate_type(cls, v):
        """Validate parameter type."""
        valid_types = ["string", "integer", "number", "boolean", "array", "object"]
        if v.lower() not in valid_types:
            raise ValueError(f"Type must be one of: {valid_types}")
        return v.lower()


class MCPTool(BaseSchema):
    """MCP tool definition."""
    
    name: str = Field(description="Tool name")
    description: str = Field(description="Tool description")
    parameters: List[MCPToolParameter] = Field(description="Tool parameters")
    returns: str = Field(description="Return type description")
    category: str = Field(default="general", description="Tool category")
    version: str = Field(default="1.0.0", description="Tool version")
    enabled: bool = Field(default=True, description="Whether tool is enabled")
    
    @validator("name")
    def validate_name(cls, v):
        """Validate tool name format."""
        if not v or not v.replace("_", "").isalnum():
            raise ValueError("Tool name must contain only alphanumeric characters and underscores")
        return v
    
    @validator("category")
    def validate_category(cls, v):
        """Validate tool category."""
        valid_categories = ["general", "kubernetes", "prometheus", "grafana", "diagnostic"]
        if v.lower() not in valid_categories:
            raise ValueError(f"Category must be one of: {valid_categories}")
        return v.lower()


class MCPToolCall(BaseSchema):
    """MCP tool call request."""
    
    tool: str = Field(description="Tool name to call")
    arguments: Dict[str, Any] = Field(description="Tool arguments")
    request_id: Optional[str] = Field(default=None, description="Request ID for tracking")
    timeout: Optional[int] = Field(default=30, description="Request timeout in seconds")
    
    @validator("tool")
    def validate_tool(cls, v):
        """Validate tool name format."""
        if not v or not v.replace("_", "").isalnum():
            raise ValueError("Tool name must contain only alphanumeric characters and underscores")
        return v
    
    @validator("timeout")
    def validate_timeout(cls, v):
        """Validate timeout value."""
        if v is not None and (v < 1 or v > 300):
            raise ValueError("Timeout must be between 1 and 300 seconds")
        return v


class MCPToolResult(BaseSchema):
    """MCP tool call result."""
    
    success: bool = Field(description="Whether tool call was successful")
    result: Any = Field(description="Tool call result")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    error_code: Optional[str] = Field(default=None, description="Error code if failed")
    execution_time: float = Field(description="Execution time in seconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Result timestamp")
    request_id: Optional[str] = Field(default=None, description="Request ID")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")
    
    @validator("error_code")
    def validate_error_code(cls, v):
        """Validate error code format."""
        if v is not None and not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Error code must be alphanumeric with underscores or hyphens")
        return v.upper() if v else v


class MCPToolCatalog(BaseSchema):
    """MCP tool catalog response."""
    
    tools: List[MCPTool] = Field(description="Available tools")
    server_name: str = Field(description="Server name")
    server_version: str = Field(description="Server version")
    protocol_version: str = Field(description="MCP protocol version")
    capabilities: Dict[str, Any] = Field(description="Server capabilities")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Catalog timestamp")
    
    @validator("protocol_version")
    def validate_protocol_version(cls, v):
        """Validate protocol version format."""
        import re
        version_pattern = r'^\d+\.\d+\.\d+$'
        if not re.match(version_pattern, v):
            raise ValueError("Protocol version must be in format 'x.y.z'")
        return v


class MCPHealthCheck(BaseSchema):
    """MCP server health check."""
    
    status: str = Field(description="Server status")
    version: str = Field(description="Server version")
    uptime: float = Field(description="Server uptime in seconds")
    tools_count: int = Field(description="Number of available tools")
    dependencies: Dict[str, str] = Field(description="Dependency status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Health check timestamp")
    
    @validator("status")
    def validate_status(cls, v):
        """Validate server status."""
        valid_statuses = ["healthy", "degraded", "unhealthy"]
        if v.lower() not in valid_statuses:
            raise ValueError(f"Status must be one of: {valid_statuses}")
        return v.lower()


class MCPMetrics(BaseSchema):
    """MCP server metrics."""
    
    total_requests: int = Field(description="Total number of requests")
    successful_requests: int = Field(description="Number of successful requests")
    failed_requests: int = Field(description="Number of failed requests")
    average_response_time: float = Field(description="Average response time in seconds")
    tools_usage: Dict[str, int] = Field(description="Tool usage statistics")
    error_rates: Dict[str, float] = Field(description="Error rates by tool")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Metrics timestamp")
    
    @validator("error_rates")
    def validate_error_rates(cls, v):
        """Validate error rates."""
        for tool, rate in v.items():
            if not 0.0 <= rate <= 1.0:
                raise ValueError(f"Error rate for {tool} must be between 0.0 and 1.0")
        return v


class MCPError(BaseSchema):
    """MCP protocol error."""
    
    error_type: str = Field(description="Error type")
    error_message: str = Field(description="Error message")
    error_code: str = Field(description="Error code")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    request_id: Optional[str] = Field(default=None, description="Request ID")
    
    @validator("error_type")
    def validate_error_type(cls, v):
        """Validate error type."""
        valid_types = ["validation_error", "tool_not_found", "execution_error", "timeout", "server_error"]
        if v.lower() not in valid_types:
            raise ValueError(f"Error type must be one of: {valid_types}")
        return v.lower()
    
    @validator("error_code")
    def validate_error_code(cls, v):
        """Validate error code format."""
        if not v or not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Error code must be alphanumeric with underscores or hyphens")
        return v.upper()


class MCPBatchRequest(BaseSchema):
    """MCP batch request for multiple tool calls."""
    
    requests: List[MCPToolCall] = Field(description="List of tool calls")
    max_concurrent: int = Field(default=5, ge=1, le=20, description="Maximum concurrent executions")
    fail_fast: bool = Field(default=False, description="Stop on first failure")
    request_id: Optional[str] = Field(default=None, description="Batch request ID")
    
    @validator("requests")
    def validate_requests(cls, v):
        """Validate requests list."""
        if not v:
            raise ValueError("Requests list cannot be empty")
        if len(v) > 100:
            raise ValueError("Maximum 100 requests per batch")
        return v


class MCPBatchResponse(BaseSchema):
    """MCP batch response for multiple tool calls."""
    
    results: List[MCPToolResult] = Field(description="Tool call results")
    total_requests: int = Field(description="Total number of requests")
    successful_requests: int = Field(description="Number of successful requests")
    failed_requests: int = Field(description="Number of failed requests")
    execution_time: float = Field(description="Total execution time in seconds")
    request_id: Optional[str] = Field(default=None, description="Batch request ID")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
