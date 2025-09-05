"""
Base schemas for common data structures.

This module provides foundational Pydantic models used throughout the application
for consistent data validation, serialization, and error handling.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator


class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        validate_assignment = True
        use_enum_values = True


class ErrorResponse(BaseSchema):
    """Standard error response format."""
    
    success: bool = Field(default=False, description="Operation success status")
    error: str = Field(description="Error message")
    error_code: str = Field(description="Machine-readable error code")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    @validator("error_code")
    def validate_error_code(cls, v):
        """Validate error code format."""
        if not v or not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Error code must be alphanumeric with underscores or hyphens")
        return v.upper()


class SuccessResponse(BaseSchema):
    """Standard success response format."""
    
    success: bool = Field(default=True, description="Operation success status")
    data: Any = Field(description="Response data")
    message: Optional[str] = Field(default=None, description="Success message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class PaginationInfo(BaseSchema):
    """Pagination information for list responses."""
    
    page: int = Field(ge=1, description="Current page number")
    page_size: int = Field(ge=1, le=1000, description="Number of items per page")
    total_items: int = Field(ge=0, description="Total number of items")
    total_pages: int = Field(ge=0, description="Total number of pages")
    has_next: bool = Field(description="Whether there are more pages")
    has_previous: bool = Field(description="Whether there are previous pages")
    
    @validator("total_pages", always=True)
    def calculate_total_pages(cls, v, values):
        """Calculate total pages based on total_items and page_size."""
        if "total_items" in values and "page_size" in values:
            return (values["total_items"] + values["page_size"] - 1) // values["page_size"]
        return v


class ResourceMetadata(BaseSchema):
    """Common Kubernetes resource metadata."""
    
    name: str = Field(description="Resource name")
    namespace: str = Field(description="Resource namespace")
    uid: str = Field(description="Resource UID")
    creation_timestamp: datetime = Field(description="Creation timestamp")
    labels: Dict[str, str] = Field(default_factory=dict, description="Resource labels")
    annotations: Dict[str, str] = Field(default_factory=dict, description="Resource annotations")
    
    @validator("name")
    def validate_name(cls, v):
        """Validate resource name format."""
        if not v or len(v) > 253:
            raise ValueError("Name must be 1-253 characters")
        if not v.replace("-", "").replace(".", "").isalnum():
            raise ValueError("Name must contain only alphanumeric characters, hyphens, and dots")
        return v


class HealthCheck(BaseSchema):
    """Health check response."""
    
    status: str = Field(description="Health status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")
    version: str = Field(description="Application version")
    uptime: float = Field(description="Uptime in seconds")
    dependencies: Dict[str, str] = Field(description="Dependency status")
    
    @validator("status")
    def validate_status(cls, v):
        """Validate health status."""
        valid_statuses = ["healthy", "degraded", "unhealthy"]
        if v.lower() not in valid_statuses:
            raise ValueError(f"Status must be one of: {valid_statuses}")
        return v.lower()


class MetricsInfo(BaseSchema):
    """Metrics information for monitoring."""
    
    metric_name: str = Field(description="Metric name")
    metric_type: str = Field(description="Metric type (counter, gauge, histogram, summary)")
    value: Union[float, int] = Field(description="Metric value")
    labels: Dict[str, str] = Field(default_factory=dict, description="Metric labels")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Metric timestamp")
    
    @validator("metric_type")
    def validate_metric_type(cls, v):
        """Validate metric type."""
        valid_types = ["counter", "gauge", "histogram", "summary"]
        if v.lower() not in valid_types:
            raise ValueError(f"Metric type must be one of: {valid_types}")
        return v.lower()


class ValidationError(BaseSchema):
    """Validation error details."""
    
    field: str = Field(description="Field that failed validation")
    message: str = Field(description="Validation error message")
    value: Any = Field(description="Value that failed validation")
    constraint: Optional[str] = Field(default=None, description="Constraint that was violated")


class BatchRequest(BaseSchema):
    """Request for batch operations."""
    
    operations: List[Dict[str, Any]] = Field(description="List of operations to execute")
    max_concurrent: int = Field(default=5, ge=1, le=20, description="Maximum concurrent operations")
    fail_fast: bool = Field(default=False, description="Stop on first failure")
    
    @validator("operations")
    def validate_operations(cls, v):
        """Validate operations list."""
        if not v:
            raise ValueError("Operations list cannot be empty")
        if len(v) > 100:
            raise ValueError("Maximum 100 operations per batch")
        return v


class BatchResponse(BaseSchema):
    """Response for batch operations."""
    
    results: List[Union[SuccessResponse, ErrorResponse]] = Field(description="Operation results")
    total_operations: int = Field(description="Total number of operations")
    successful_operations: int = Field(description="Number of successful operations")
    failed_operations: int = Field(description="Number of failed operations")
    execution_time: float = Field(description="Total execution time in seconds")
