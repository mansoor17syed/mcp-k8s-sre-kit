"""
Grafana-specific schemas for MCP tools.

This module defines Pydantic models for Grafana dashboard operations,
including dashboard linking, panel access, and URL generation.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator
from .base import BaseSchema


class GrafanaDashboard(BaseSchema):
    """Grafana dashboard information."""
    
    uid: str = Field(description="Dashboard UID")
    title: str = Field(description="Dashboard title")
    url: str = Field(description="Dashboard URL")
    description: Optional[str] = Field(default=None, description="Dashboard description")
    tags: List[str] = Field(default_factory=list, description="Dashboard tags")
    version: int = Field(description="Dashboard version")
    folder_title: Optional[str] = Field(default=None, description="Folder title")
    folder_uid: Optional[str] = Field(default=None, description="Folder UID")
    
    @validator("uid")
    def validate_uid(cls, v):
        """Validate dashboard UID format."""
        if not v or len(v) > 40:
            raise ValueError("Dashboard UID must be 1-40 characters")
        if not v.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Dashboard UID must contain only alphanumeric characters, hyphens, and underscores")
        return v


class GrafanaPanel(BaseSchema):
    """Grafana panel information."""
    
    id: int = Field(description="Panel ID")
    title: str = Field(description="Panel title")
    type: str = Field(description="Panel type")
    url: str = Field(description="Panel URL")
    description: Optional[str] = Field(default=None, description="Panel description")
    targets: List[Dict[str, Any]] = Field(default_factory=list, description="Panel targets")
    
    @validator("type")
    def validate_type(cls, v):
        """Validate panel type."""
        valid_types = [
            "graph", "singlestat", "table", "text", "heatmap", "alertlist",
            "dashlist", "logs", "news", "pluginlist", "row", "stat", "timeseries"
        ]
        if v.lower() not in valid_types:
            raise ValueError(f"Panel type must be one of: {valid_types}")
        return v.lower()


class GrafanaLinkRequest(BaseSchema):
    """Request schema for Grafana dashboard links."""
    
    kind: str = Field(description="Resource kind (Pod, Deployment, Service, etc.)")
    namespace: str = Field(description="Resource namespace")
    name: str = Field(description="Resource name")
    dashboard_uid: Optional[str] = Field(default=None, description="Specific dashboard UID")
    panel_id: Optional[int] = Field(default=None, description="Specific panel ID")
    time_range: Optional[str] = Field(default="1h", description="Time range for dashboard")
    variables: Optional[Dict[str, str]] = Field(default=None, description="Dashboard variables")
    
    @validator("kind")
    def validate_kind(cls, v):
        """Validate resource kind."""
        valid_kinds = ["Pod", "Deployment", "Service", "ConfigMap", "Secret", "Namespace", "Node"]
        if v not in valid_kinds:
            raise ValueError(f"Kind must be one of: {valid_kinds}")
        return v
    
    @validator("namespace")
    def validate_namespace(cls, v):
        """Validate namespace format."""
        if not v or len(v) > 63:
            raise ValueError("Namespace must be 1-63 characters")
        return v
    
    @validator("name")
    def validate_name(cls, v):
        """Validate resource name format."""
        if not v or len(v) > 253:
            raise ValueError("Name must be 1-253 characters")
        return v
    
    @validator("time_range")
    def validate_time_range(cls, v):
        """Validate time range format."""
        if not v:
            return "1h"
        
        # Basic time range validation (should be like "1h", "6h", "1d", etc.)
        import re
        time_pattern = r'^\d+[smhd]$'
        if not re.match(time_pattern, v):
            raise ValueError("Time range must be in format like '1h', '6h', '1d'")
        
        return v


class GrafanaLinkResponse(BaseSchema):
    """Response schema for Grafana dashboard links."""
    
    kind: str = Field(description="Resource kind")
    namespace: str = Field(description="Resource namespace")
    name: str = Field(description="Resource name")
    dashboards: List[GrafanaDashboard] = Field(description="Available dashboards")
    panels: List[GrafanaPanel] = Field(default_factory=list, description="Specific panels")
    primary_dashboard: Optional[GrafanaDashboard] = Field(default=None, description="Primary dashboard")
    time_range: str = Field(description="Applied time range")
    variables: Dict[str, str] = Field(default_factory=dict, description="Applied variables")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class GrafanaMappingRule(BaseSchema):
    """Dashboard mapping rule for resource matching."""
    
    kind: str = Field(description="Resource kind to match")
    namespace_pattern: Optional[str] = Field(default=None, description="Namespace pattern (regex)")
    name_pattern: Optional[str] = Field(default=None, description="Name pattern (regex)")
    dashboard_uid: str = Field(description="Target dashboard UID")
    panel_id: Optional[int] = Field(default=None, description="Target panel ID")
    priority: int = Field(default=100, description="Rule priority (higher = more specific)")
    variables: Dict[str, str] = Field(default_factory=dict, description="Default variables")
    
    @validator("kind")
    def validate_kind(cls, v):
        """Validate resource kind."""
        valid_kinds = ["Pod", "Deployment", "Service", "ConfigMap", "Secret", "Namespace", "Node", "*"]
        if v not in valid_kinds:
            raise ValueError(f"Kind must be one of: {valid_kinds}")
        return v
    
    @validator("priority")
    def validate_priority(cls, v):
        """Validate priority value."""
        if not 0 <= v <= 1000:
            raise ValueError("Priority must be between 0 and 1000")
        return v


class GrafanaConfig(BaseSchema):
    """Grafana configuration for dashboard mapping."""
    
    base_url: str = Field(description="Grafana base URL")
    api_key: Optional[str] = Field(default=None, description="Grafana API key")
    default_dashboard_uid: str = Field(description="Default dashboard UID")
    mapping_rules: List[GrafanaMappingRule] = Field(description="Dashboard mapping rules")
    timeout: int = Field(default=30, description="Request timeout in seconds")
    verify_ssl: bool = Field(default=True, description="Verify SSL certificates")
    
    @validator("base_url")
    def validate_base_url(cls, v):
        """Validate base URL format."""
        if not v.startswith(("http://", "https://")):
            raise ValueError("Base URL must start with http:// or https://")
        return v.rstrip("/")
    
    @validator("mapping_rules")
    def validate_mapping_rules(cls, v):
        """Validate mapping rules."""
        if not v:
            raise ValueError("At least one mapping rule is required")
        return v


class GrafanaSnapshot(BaseSchema):
    """Grafana snapshot information."""
    
    id: int = Field(description="Snapshot ID")
    name: str = Field(description="Snapshot name")
    url: str = Field(description="Snapshot URL")
    key: str = Field(description="Snapshot key")
    delete_key: str = Field(description="Snapshot delete key")
    external_url: Optional[str] = Field(default=None, description="External snapshot URL")
    expires: Optional[datetime] = Field(default=None, description="Snapshot expiration")
    created: datetime = Field(description="Snapshot creation time")
    
    @validator("name")
    def validate_name(cls, v):
        """Validate snapshot name."""
        if not v or len(v) > 100:
            raise ValueError("Snapshot name must be 1-100 characters")
        return v


class GrafanaAnnotation(BaseSchema):
    """Grafana annotation information."""
    
    id: int = Field(description="Annotation ID")
    text: str = Field(description="Annotation text")
    tags: List[str] = Field(default_factory=list, description="Annotation tags")
    time: datetime = Field(description="Annotation time")
    time_end: Optional[datetime] = Field(default=None, description="Annotation end time")
    dashboard_id: Optional[int] = Field(default=None, description="Dashboard ID")
    panel_id: Optional[int] = Field(default=None, description="Panel ID")
    
    @validator("text")
    def validate_text(cls, v):
        """Validate annotation text."""
        if not v or len(v) > 1000:
            raise ValueError("Annotation text must be 1-1000 characters")
        return v


class GrafanaError(BaseSchema):
    """Grafana operation error information."""
    
    error_type: str = Field(description="Error type")
    error_message: str = Field(description="Error message")
    operation: str = Field(description="Operation that failed")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    @validator("error_type")
    def validate_error_type(cls, v):
        """Validate error type."""
        valid_types = ["connection_error", "authentication_error", "not_found", "permission_denied", "server_error"]
        if v.lower() not in valid_types:
            raise ValueError(f"Error type must be one of: {valid_types}")
        return v.lower()
