"""
Grafana MCP tool implementations.

This module contains MCP tool implementations for Grafana operations
including dashboard linking and URL generation.
"""

import time
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode, quote

import httpx

from ..schemas.mcp import MCPTool, MCPToolParameter
from ..schemas.grafana import (
    GrafanaLinkRequest, GrafanaLinkResponse, GrafanaDashboard,
    GrafanaMappingRule, GrafanaConfig,
)
from ..utils.logging import get_logger
from ..utils.metrics import record_grafana_request
from ..config import get_settings

logger = get_logger(__name__)

# Get settings
settings = get_settings()

# Default dashboard mappings
DEFAULT_DASHBOARD_MAPPINGS = {
    "Pod": {
        "dashboard_uid": "k8s-pod-dashboard",
        "title": "Kubernetes Pod Dashboard",
        "description": "Pod metrics and logs dashboard",
    },
    "Deployment": {
        "dashboard_uid": "k8s-deployment-dashboard", 
        "title": "Kubernetes Deployment Dashboard",
        "description": "Deployment metrics and status dashboard",
    },
    "Service": {
        "dashboard_uid": "k8s-service-dashboard",
        "title": "Kubernetes Service Dashboard", 
        "description": "Service metrics and endpoints dashboard",
    },
    "Namespace": {
        "dashboard_uid": "k8s-namespace-dashboard",
        "title": "Kubernetes Namespace Dashboard",
        "description": "Namespace overview and resource usage dashboard",
    },
    "Node": {
        "dashboard_uid": "k8s-node-dashboard",
        "title": "Kubernetes Node Dashboard",
        "description": "Node metrics and resource utilization dashboard",
    },
}


# Grafana Link Tool
grafana_link_tool = MCPTool(
    name="grafana_link",
    description="Generate Grafana dashboard links for Kubernetes resources",
    parameters=[
        MCPToolParameter(
            name="kind",
            type="string",
            description="Resource kind (Pod, Deployment, Service, etc.)",
            required=True,
            enum=["Pod", "Deployment", "Service", "ConfigMap", "Secret", "Namespace", "Node"],
        ),
        MCPToolParameter(
            name="namespace",
            type="string",
            description="Resource namespace",
            required=True,
        ),
        MCPToolParameter(
            name="name",
            type="string",
            description="Resource name",
            required=True,
        ),
        MCPToolParameter(
            name="dashboard_uid",
            type="string",
            description="Specific dashboard UID (optional, uses default mapping if not specified)",
            required=False,
        ),
        MCPToolParameter(
            name="panel_id",
            type="integer",
            description="Specific panel ID (optional)",
            required=False,
        ),
        MCPToolParameter(
            name="time_range",
            type="string",
            description="Time range for dashboard (default: '1h')",
            required=False,
            default="1h",
        ),
        MCPToolParameter(
            name="variables",
            type="object",
            description="Dashboard variables as key-value pairs",
            required=False,
        ),
    ],
    returns="Grafana dashboard URLs and metadata for the specified resource",
    category="grafana",
)


async def grafana_link_handler(arguments: Dict[str, Any]) -> GrafanaLinkResponse:
    """
    Handle grafana_link tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        Grafana link response
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = GrafanaLinkRequest(**arguments)
        
        # Get dashboard mapping
        dashboard_mapping = get_dashboard_mapping(
            request.kind,
            request.namespace,
            request.name,
            request.dashboard_uid
        )
        
        # Generate dashboard URLs
        dashboards = []
        primary_dashboard = None
        
        if dashboard_mapping:
            dashboard = create_dashboard_object(
                dashboard_mapping,
                request.kind,
                request.namespace,
                request.name,
                request.time_range,
                request.variables or {}
            )
            dashboards.append(dashboard)
            primary_dashboard = dashboard
        
        # Generate additional related dashboards
        related_dashboards = generate_related_dashboards(
            request.kind,
            request.namespace,
            request.name,
            request.time_range,
            request.variables or {}
        )
        dashboards.extend(related_dashboards)
        
        # Record metrics
        duration = time.time() - start_time
        record_grafana_request('dashboard_link', True, duration)
        
        logger.info(
            "Generated Grafana links",
            kind=request.kind,
            namespace=request.namespace,
            name=request.name,
            dashboard_count=len(dashboards),
            duration=duration
        )
        
        return GrafanaLinkResponse(
            kind=request.kind,
            namespace=request.namespace,
            name=request.name,
            dashboards=dashboards,
            primary_dashboard=primary_dashboard,
            time_range=request.time_range,
            variables=request.variables or {},
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_grafana_request('dashboard_link', False, duration)
        
        logger.error(f"Failed to generate Grafana links: {e}", exc_info=True)
        raise


def get_dashboard_mapping(
    kind: str,
    namespace: str,
    name: str,
    dashboard_uid: Optional[str] = None
) -> Optional[Dict[str, str]]:
    """
    Get dashboard mapping for a resource.
    
    Args:
        kind: Resource kind
        namespace: Resource namespace
        name: Resource name
        dashboard_uid: Specific dashboard UID
        
    Returns:
        Dashboard mapping or None if not found
    """
    if dashboard_uid:
        # Use specific dashboard UID
        return {
            "dashboard_uid": dashboard_uid,
            "title": f"Custom Dashboard for {kind}",
            "description": f"Custom dashboard for {kind} {name} in {namespace}",
        }
    
    # Use default mapping
    return DEFAULT_DASHBOARD_MAPPINGS.get(kind)


def create_dashboard_object(
    mapping: Dict[str, str],
    kind: str,
    namespace: str,
    name: str,
    time_range: str,
    variables: Dict[str, str]
) -> GrafanaDashboard:
    """
    Create a Grafana dashboard object.
    
    Args:
        mapping: Dashboard mapping
        kind: Resource kind
        namespace: Resource namespace
        name: Resource name
        time_range: Time range
        variables: Dashboard variables
        
    Returns:
        Grafana dashboard object
    """
    # Build dashboard URL
    base_url = settings.grafana_url.rstrip('/')
    dashboard_uid = mapping['dashboard_uid']
    
    # Prepare URL parameters
    url_params = {
        'var-namespace': namespace,
        'var-pod': name if kind == 'Pod' else '',
        'var-deployment': name if kind == 'Deployment' else '',
        'var-service': name if kind == 'Service' else '',
        'var-node': name if kind == 'Node' else '',
        'from': f'now-{time_range}',
        'to': 'now',
    }
    
    # Add custom variables
    url_params.update(variables)
    
    # Build URL
    dashboard_url = f"{base_url}/d/{dashboard_uid}?{urlencode(url_params)}"
    
    return GrafanaDashboard(
        uid=dashboard_uid,
        title=mapping['title'],
        url=dashboard_url,
        description=mapping['description'],
        tags=['kubernetes', kind.lower()],
        version=1,
    )


def generate_related_dashboards(
    kind: str,
    namespace: str,
    name: str,
    time_range: str,
    variables: Dict[str, str]
) -> List[GrafanaDashboard]:
    """
    Generate related dashboards for a resource.
    
    Args:
        kind: Resource kind
        namespace: Resource namespace
        name: Resource name
        time_range: Time range
        variables: Dashboard variables
        
    Returns:
        List of related dashboard objects
    """
    related_dashboards = []
    base_url = settings.grafana_url.rstrip('/')
    
    # Always include cluster overview
    cluster_dashboard = GrafanaDashboard(
        uid="k8s-cluster-overview",
        title="Kubernetes Cluster Overview",
        url=f"{base_url}/d/k8s-cluster-overview?from=now-{time_range}&to=now",
        description="Cluster-wide metrics and resource usage",
        tags=['kubernetes', 'cluster'],
        version=1,
    )
    related_dashboards.append(cluster_dashboard)
    
    # Add namespace-specific dashboard
    if kind != 'Namespace':
        namespace_dashboard = GrafanaDashboard(
            uid="k8s-namespace-dashboard",
            title=f"Namespace: {namespace}",
            url=f"{base_url}/d/k8s-namespace-dashboard?var-namespace={namespace}&from=now-{time_range}&to=now",
            description=f"Namespace overview for {namespace}",
            tags=['kubernetes', 'namespace'],
            version=1,
        )
        related_dashboards.append(namespace_dashboard)
    
    # Add kind-specific related dashboards
    if kind == 'Pod':
        # Add node dashboard if pod is on a specific node
        node_dashboard = GrafanaDashboard(
            uid="k8s-node-dashboard",
            title="Node Metrics",
            url=f"{base_url}/d/k8s-node-dashboard?from=now-{time_range}&to=now",
            description="Node metrics and resource utilization",
            tags=['kubernetes', 'node'],
            version=1,
        )
        related_dashboards.append(node_dashboard)
    
    elif kind == 'Deployment':
        # Add pod dashboard for deployment pods
        pod_dashboard = GrafanaDashboard(
            uid="k8s-pod-dashboard",
            title=f"Pods for {name}",
            url=f"{base_url}/d/k8s-pod-dashboard?var-deployment={name}&var-namespace={namespace}&from=now-{time_range}&to=now",
            description=f"Pod metrics for deployment {name}",
            tags=['kubernetes', 'pod'],
            version=1,
        )
        related_dashboards.append(pod_dashboard)
    
    return related_dashboards


async def test_grafana_connection() -> bool:
    """
    Test Grafana connection.
    
    Returns:
        True if connection is successful, False otherwise
    """
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(f"{settings.grafana_url}/api/health")
            response.raise_for_status()
            return True
    except Exception as e:
        logger.error(f"Grafana connection test failed: {e}")
        return False


def get_grafana_config() -> GrafanaConfig:
    """
    Get Grafana configuration.
    
    Returns:
        Grafana configuration object
    """
    # Create mapping rules from default mappings
    mapping_rules = []
    for kind, mapping in DEFAULT_DASHBOARD_MAPPINGS.items():
        rule = GrafanaMappingRule(
            kind=kind,
            dashboard_uid=mapping['dashboard_uid'],
            priority=100,
        )
        mapping_rules.append(rule)
    
    return GrafanaConfig(
        base_url=settings.grafana_url,
        api_key=settings.grafana_api_key,
        default_dashboard_uid=settings.grafana_default_dashboard_uid,
        mapping_rules=mapping_rules,
        timeout=30,
        verify_ssl=True,
    )
