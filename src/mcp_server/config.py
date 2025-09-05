"""
Configuration management for the K8s MCP Server.

This module handles all configuration settings including environment variables,
default values, and validation using Pydantic settings.
"""

import os
from typing import List, Optional
from pydantic import BaseModel, Field, validator


class Settings(BaseModel):
    """Application settings with validation and environment variable support."""
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    
    # Kubernetes Configuration
    kubeconfig_path: Optional[str] = Field(default=None, description="Path to kubeconfig file")
    in_cluster: bool = Field(default=False, description="Running in Kubernetes cluster")
    namespace_allowlist: List[str] = Field(
        default=["default", "kube-system", "monitoring"],
        description="Allowed namespaces for operations"
    )
    
    # Prometheus Configuration
    prometheus_url: str = Field(
        default="http://localhost:9090",
        description="Prometheus server URL"
    )
    prometheus_timeout: int = Field(default=30, description="Prometheus request timeout in seconds")
    prometheus_max_query_range: int = Field(
        default=3600,
        description="Maximum query range in seconds (1 hour)"
    )
    
    # Grafana Configuration
    grafana_url: str = Field(
        default="http://localhost:3000",
        description="Grafana server URL"
    )
    grafana_api_key: Optional[str] = Field(default=None, description="Grafana API key")
    grafana_default_dashboard_uid: str = Field(
        default="k8s-cluster-monitoring",
        description="Default Grafana dashboard UID"
    )
    
    # Security Configuration
    write_ops_enabled: bool = Field(default=False, description="Enable write operations")
    approval_token: Optional[str] = Field(default=None, description="Approval token for write ops")
    tool_allowlist: List[str] = Field(
        default=[
            "get_pods",
            "get_pod_logs", 
            "describe_deployment",
            "get_events",
            "promql_instant",
            "promql_range",
            "grafana_link",
            "why_slow"
        ],
        description="Allowed MCP tools"
    )
    
    # Performance Configuration
    max_log_lines: int = Field(default=500, description="Maximum log lines to return")
    max_log_bytes: int = Field(default=1024 * 1024, description="Maximum log bytes (1MB)")
    cache_ttl: int = Field(default=300, description="Cache TTL in seconds")
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @validator("log_level")
    def validate_log_level(cls, v):
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of: {valid_levels}")
        return v.upper()
    
    @validator("prometheus_url")
    def validate_prometheus_url(cls, v):
        """Validate Prometheus URL format."""
        if not v.startswith(("http://", "https://")):
            raise ValueError("Prometheus URL must start with http:// or https://")
        return v.rstrip("/")
    
    @validator("grafana_url")
    def validate_grafana_url(cls, v):
        """Validate Grafana URL format."""
        if not v.startswith(("http://", "https://")):
            raise ValueError("Grafana URL must start with http:// or https://")
        return v.rstrip("/")
    
    @validator("namespace_allowlist")
    def validate_namespace_allowlist(cls, v):
        """Validate namespace allowlist."""
        if not v:
            raise ValueError("Namespace allowlist cannot be empty")
        return v
    
    @validator("tool_allowlist")
    def validate_tool_allowlist(cls, v):
        """Validate tool allowlist."""
        if not v:
            raise ValueError("Tool allowlist cannot be empty")
        return v


def get_settings() -> Settings:
    """Get application settings from environment variables."""
    return Settings(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        debug=os.getenv("DEBUG", "false").lower() == "true",
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        kubeconfig_path=os.getenv("KUBECONFIG"),
        in_cluster=os.getenv("IN_CLUSTER", "false").lower() == "true",
        namespace_allowlist=os.getenv("NAMESPACE_ALLOWLIST", "default,kube-system,monitoring").split(","),
        prometheus_url=os.getenv("PROMETHEUS_URL", "http://localhost:9090"),
        prometheus_timeout=int(os.getenv("PROMETHEUS_TIMEOUT", "30")),
        prometheus_max_query_range=int(os.getenv("PROMETHEUS_MAX_QUERY_RANGE", "3600")),
        grafana_url=os.getenv("GRAFANA_URL", "http://localhost:3000"),
        grafana_api_key=os.getenv("GRAFANA_API_KEY"),
        grafana_default_dashboard_uid=os.getenv("GRAFANA_DEFAULT_DASHBOARD_UID", "k8s-cluster-monitoring"),
        write_ops_enabled=os.getenv("WRITE_OPS_ENABLED", "false").lower() == "true",
        approval_token=os.getenv("APPROVAL_TOKEN"),
        tool_allowlist=os.getenv("TOOL_ALLOWLIST", "get_pods,get_pod_logs,describe_deployment,get_events,promql_instant,promql_range,grafana_link,why_slow").split(","),
        max_log_lines=int(os.getenv("MAX_LOG_LINES", "500")),
        max_log_bytes=int(os.getenv("MAX_LOG_BYTES", str(1024 * 1024))),
        cache_ttl=int(os.getenv("CACHE_TTL", "300")),
    )


# Global settings instance
settings = get_settings()


def is_namespace_allowed(namespace: str) -> bool:
    """Check if namespace is in allowlist."""
    return namespace in settings.namespace_allowlist


def is_tool_allowed(tool_name: str) -> bool:
    """Check if tool is in allowlist."""
    return tool_name in settings.tool_allowlist


def is_write_operation_allowed() -> bool:
    """Check if write operations are enabled."""
    return settings.write_ops_enabled
