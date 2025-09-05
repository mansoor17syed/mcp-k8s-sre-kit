"""
Prometheus-specific schemas for MCP tools.

This module defines Pydantic models for Prometheus query operations,
including instant queries, range queries, and result validation.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator
from .base import BaseSchema


class PromQLRequest(BaseSchema):
    """Request schema for Prometheus instant queries."""
    
    query: str = Field(description="PromQL query string")
    time: Optional[datetime] = Field(default=None, description="Query time (defaults to now)")
    
    @validator("query")
    def validate_query(cls, v):
        """Basic PromQL query validation."""
        if not v or not v.strip():
            raise ValueError("Query cannot be empty")
        
        # Basic security checks
        dangerous_functions = ["eval", "exec", "system"]
        query_lower = v.lower()
        for func in dangerous_functions:
            if func in query_lower:
                raise ValueError(f"Query contains potentially dangerous function: {func}")
        
        # Check for reasonable length
        if len(v) > 1000:
            raise ValueError("Query too long (max 1000 characters)")
        
        return v.strip()


class PromQLRangeRequest(BaseSchema):
    """Request schema for Prometheus range queries."""
    
    query: str = Field(description="PromQL query string")
    start: datetime = Field(description="Start time for range query")
    end: datetime = Field(description="End time for range query")
    step: Optional[str] = Field(default="15s", description="Query step size")
    
    @validator("query")
    def validate_query(cls, v):
        """Basic PromQL query validation."""
        if not v or not v.strip():
            raise ValueError("Query cannot be empty")
        
        # Basic security checks
        dangerous_functions = ["eval", "exec", "system"]
        query_lower = v.lower()
        for func in dangerous_functions:
            if func in query_lower:
                raise ValueError(f"Query contains potentially dangerous function: {func}")
        
        # Check for reasonable length
        if len(v) > 1000:
            raise ValueError("Query too long (max 1000 characters)")
        
        return v.strip()
    
    @validator("step")
    def validate_step(cls, v):
        """Validate step size format."""
        if not v:
            return "15s"
        
        # Basic step validation (should be like "15s", "1m", "5m", etc.)
        import re
        step_pattern = r'^\d+[smhd]$'
        if not re.match(step_pattern, v):
            raise ValueError("Step must be in format like '15s', '1m', '5m', '1h', '1d'")
        
        return v
    
    @validator("end")
    def validate_time_range(cls, v, values):
        """Validate time range."""
        if "start" in values:
            start = values["start"]
            if v <= start:
                raise ValueError("End time must be after start time")
            
            # Check maximum range (1 hour by default)
            max_range_hours = 1
            if (v - start).total_seconds() > max_range_hours * 3600:
                raise ValueError(f"Time range cannot exceed {max_range_hours} hour(s)")
        
        return v


class PromQLResult(BaseSchema):
    """Individual Prometheus query result."""
    
    metric: Dict[str, str] = Field(description="Metric labels")
    value: Union[float, str] = Field(description="Metric value")
    timestamp: Optional[float] = Field(default=None, description="Value timestamp")


class PromQLRangeResult(BaseSchema):
    """Individual Prometheus range query result."""
    
    metric: Dict[str, str] = Field(description="Metric labels")
    values: List[List[Union[float, str]]] = Field(description="Time series values")


class PromQLResponse(BaseSchema):
    """Response schema for Prometheus instant queries."""
    
    result_type: str = Field(description="Result type (vector, scalar, string, matrix)")
    result: List[PromQLResult] = Field(description="Query results")
    query: str = Field(description="Original query")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Query timestamp")
    execution_time: float = Field(description="Query execution time in seconds")
    warnings: List[str] = Field(default_factory=list, description="Query warnings")
    
    @validator("result_type")
    def validate_result_type(cls, v):
        """Validate result type."""
        valid_types = ["vector", "scalar", "string", "matrix"]
        if v.lower() not in valid_types:
            raise ValueError(f"Result type must be one of: {valid_types}")
        return v.lower()


class PromQLRangeResponse(BaseSchema):
    """Response schema for Prometheus range queries."""
    
    result_type: str = Field(description="Result type (matrix)")
    result: List[PromQLRangeResult] = Field(description="Query results")
    query: str = Field(description="Original query")
    start_time: datetime = Field(description="Query start time")
    end_time: datetime = Field(description="Query end time")
    step: str = Field(description="Query step size")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Query timestamp")
    execution_time: float = Field(description="Query execution time in seconds")
    warnings: List[str] = Field(default_factory=list, description="Query warnings")
    
    @validator("result_type")
    def validate_result_type(cls, v):
        """Validate result type."""
        if v.lower() != "matrix":
            raise ValueError("Range query result type must be 'matrix'")
        return v.lower()


class PromQLError(BaseSchema):
    """Prometheus query error information."""
    
    error_type: str = Field(description="Error type")
    error_message: str = Field(description="Error message")
    query: str = Field(description="Query that caused error")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    @validator("error_type")
    def validate_error_type(cls, v):
        """Validate error type."""
        valid_types = ["timeout", "invalid_query", "server_error", "network_error"]
        if v.lower() not in valid_types:
            raise ValueError(f"Error type must be one of: {valid_types}")
        return v.lower()


class PromQLQueryInfo(BaseSchema):
    """Information about a PromQL query."""
    
    query: str = Field(description="Query string")
    query_type: str = Field(description="Query type (instant, range)")
    execution_time: float = Field(description="Execution time in seconds")
    result_count: int = Field(description="Number of results")
    cache_hit: bool = Field(default=False, description="Whether result was cached")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Query timestamp")
    
    @validator("query_type")
    def validate_query_type(cls, v):
        """Validate query type."""
        valid_types = ["instant", "range"]
        if v.lower() not in valid_types:
            raise ValueError(f"Query type must be one of: {valid_types}")
        return v.lower()


class PromQLStats(BaseSchema):
    """Prometheus query statistics."""
    
    total_queries: int = Field(description="Total number of queries")
    successful_queries: int = Field(description="Number of successful queries")
    failed_queries: int = Field(description="Number of failed queries")
    average_execution_time: float = Field(description="Average execution time in seconds")
    cache_hit_rate: float = Field(description="Cache hit rate (0.0 to 1.0)")
    most_common_queries: List[Dict[str, Any]] = Field(description="Most frequently used queries")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Stats timestamp")
    
    @validator("cache_hit_rate")
    def validate_cache_hit_rate(cls, v):
        """Validate cache hit rate."""
        if not 0.0 <= v <= 1.0:
            raise ValueError("Cache hit rate must be between 0.0 and 1.0")
        return v
