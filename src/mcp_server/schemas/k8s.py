"""
Kubernetes-specific schemas for MCP tools.

This module defines Pydantic models for Kubernetes resource operations,
including pod management, deployment inspection, and event monitoring.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator
from .base import BaseSchema


class ContainerState(BaseSchema):
    """Container state information."""
    
    state: str = Field(description="Container state (running, waiting, terminated)")
    reason: Optional[str] = Field(default=None, description="State reason")
    message: Optional[str] = Field(default=None, description="State message")
    started_at: Optional[datetime] = Field(default=None, description="Start time")
    finished_at: Optional[datetime] = Field(default=None, description="Finish time")
    exit_code: Optional[int] = Field(default=None, description="Exit code")
    restart_count: int = Field(default=0, description="Number of restarts")
    
    @validator("state")
    def validate_state(cls, v):
        """Validate container state."""
        valid_states = ["running", "waiting", "terminated"]
        if v.lower() not in valid_states:
            raise ValueError(f"State must be one of: {valid_states}")
        return v.lower()


class PodInfo(BaseSchema):
    """Pod information for MCP responses."""
    
    name: str = Field(description="Pod name")
    namespace: str = Field(description="Pod namespace")
    phase: str = Field(description="Pod phase")
    node_name: Optional[str] = Field(default=None, description="Node name")
    creation_timestamp: datetime = Field(description="Creation timestamp")
    labels: Dict[str, str] = Field(default_factory=dict, description="Pod labels")
    annotations: Dict[str, str] = Field(default_factory=dict, description="Pod annotations")
    containers: List[Dict[str, Any]] = Field(description="Container information")
    restart_count: int = Field(default=0, description="Total restart count")
    ready_containers: int = Field(description="Number of ready containers")
    total_containers: int = Field(description="Total number of containers")
    age: str = Field(description="Pod age (human readable)")
    
    @validator("phase")
    def validate_phase(cls, v):
        """Validate pod phase."""
        valid_phases = ["pending", "running", "succeeded", "failed", "unknown"]
        if v.lower() not in valid_phases:
            raise ValueError(f"Phase must be one of: {valid_phases}")
        return v.lower()


class PodLogsRequest(BaseSchema):
    """Request schema for pod logs."""
    
    namespace: str = Field(description="Pod namespace")
    pod_name: str = Field(description="Pod name")
    container: Optional[str] = Field(default=None, description="Container name")
    tail_lines: int = Field(default=500, ge=1, le=10000, description="Number of lines to return")
    follow: bool = Field(default=False, description="Follow logs")
    previous: bool = Field(default=False, description="Previous container logs")
    timestamps: bool = Field(default=True, description="Include timestamps")
    
    @validator("namespace")
    def validate_namespace(cls, v):
        """Validate namespace format."""
        if not v or len(v) > 63:
            raise ValueError("Namespace must be 1-63 characters")
        if not v.replace("-", "").isalnum():
            raise ValueError("Namespace must contain only alphanumeric characters and hyphens")
        return v
    
    @validator("pod_name")
    def validate_pod_name(cls, v):
        """Validate pod name format."""
        if not v or len(v) > 253:
            raise ValueError("Pod name must be 1-253 characters")
        if not v.replace("-", "").replace(".", "").isalnum():
            raise ValueError("Pod name must contain only alphanumeric characters, hyphens, and dots")
        return v


class PodLogsResponse(BaseSchema):
    """Response schema for pod logs."""
    
    namespace: str = Field(description="Pod namespace")
    pod_name: str = Field(description="Pod name")
    container: Optional[str] = Field(default=None, description="Container name")
    logs: List[str] = Field(description="Log lines")
    total_lines: int = Field(description="Total number of log lines")
    truncated: bool = Field(default=False, description="Whether logs were truncated")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class DeploymentInfo(BaseSchema):
    """Deployment information for MCP responses."""
    
    name: str = Field(description="Deployment name")
    namespace: str = Field(description="Deployment namespace")
    replicas: int = Field(description="Desired replicas")
    ready_replicas: int = Field(description="Ready replicas")
    available_replicas: int = Field(description="Available replicas")
    updated_replicas: int = Field(description="Updated replicas")
    conditions: List[Dict[str, Any]] = Field(description="Deployment conditions")
    strategy: str = Field(description="Deployment strategy")
    image_versions: List[str] = Field(description="Container image versions")
    last_rollout: Optional[datetime] = Field(default=None, description="Last rollout time")
    age: str = Field(description="Deployment age (human readable)")
    labels: Dict[str, str] = Field(default_factory=dict, description="Deployment labels")
    annotations: Dict[str, str] = Field(default_factory=dict, description="Deployment annotations")


class EventInfo(BaseSchema):
    """Event information for MCP responses."""
    
    name: str = Field(description="Event name")
    namespace: str = Field(description="Event namespace")
    type: str = Field(description="Event type")
    reason: str = Field(description="Event reason")
    message: str = Field(description="Event message")
    count: int = Field(description="Event count")
    first_timestamp: datetime = Field(description="First occurrence")
    last_timestamp: datetime = Field(description="Last occurrence")
    involved_object: Dict[str, str] = Field(description="Involved object")
    source: Dict[str, str] = Field(description="Event source")
    
    @validator("type")
    def validate_type(cls, v):
        """Validate event type."""
        valid_types = ["normal", "warning"]
        if v.lower() not in valid_types:
            raise ValueError(f"Event type must be one of: {valid_types}")
        return v.lower()


# Request schemas
class PodsRequest(BaseSchema):
    """Request schema for listing pods."""
    
    namespace: str = Field(default="default", description="Namespace to list pods from")
    label_selector: Optional[str] = Field(default=None, description="Label selector")
    field_selector: Optional[str] = Field(default=None, description="Field selector")
    limit: int = Field(default=100, ge=1, le=1000, description="Maximum number of pods")
    
    @validator("namespace")
    def validate_namespace(cls, v):
        """Validate namespace format."""
        if not v or len(v) > 63:
            raise ValueError("Namespace must be 1-63 characters")
        return v


class PodsResponse(BaseSchema):
    """Response schema for listing pods."""
    
    namespace: str = Field(description="Namespace")
    pods: List[PodInfo] = Field(description="List of pods")
    total_count: int = Field(description="Total number of pods")
    filtered_count: int = Field(description="Number of pods after filtering")


class DeploymentRequest(BaseSchema):
    """Request schema for describing deployment."""
    
    namespace: str = Field(description="Deployment namespace")
    name: str = Field(description="Deployment name")
    
    @validator("namespace")
    def validate_namespace(cls, v):
        """Validate namespace format."""
        if not v or len(v) > 63:
            raise ValueError("Namespace must be 1-63 characters")
        return v
    
    @validator("name")
    def validate_name(cls, v):
        """Validate deployment name format."""
        if not v or len(v) > 253:
            raise ValueError("Deployment name must be 1-253 characters")
        return v


class DeploymentResponse(BaseSchema):
    """Response schema for deployment description."""
    
    deployment: DeploymentInfo = Field(description="Deployment information")
    exists: bool = Field(description="Whether deployment exists")


class EventsRequest(BaseSchema):
    """Request schema for listing events."""
    
    namespace: Optional[str] = Field(default=None, description="Namespace to filter events")
    kind: Optional[str] = Field(default=None, description="Resource kind to filter")
    name: Optional[str] = Field(default=None, description="Resource name to filter")
    limit: int = Field(default=100, ge=1, le=1000, description="Maximum number of events")
    
    @validator("kind")
    def validate_kind(cls, v):
        """Validate resource kind."""
        if v is not None:
            valid_kinds = ["Pod", "Deployment", "Service", "ConfigMap", "Secret"]
            if v not in valid_kinds:
                raise ValueError(f"Kind must be one of: {valid_kinds}")
        return v


class EventsResponse(BaseSchema):
    """Response schema for listing events."""
    
    namespace: Optional[str] = Field(default=None, description="Filtered namespace")
    kind: Optional[str] = Field(default=None, description="Filtered resource kind")
    name: Optional[str] = Field(default=None, description="Filtered resource name")
    events: List[EventInfo] = Field(description="List of events")
    total_count: int = Field(description="Total number of events")
    filtered_count: int = Field(description="Number of events after filtering")
