"""
Kubernetes MCP tool implementations.

This module contains MCP tool implementations for Kubernetes operations
including pod management, deployment inspection, and event monitoring.
"""

import time
from typing import Any, Dict, List, Optional

from ..schemas.mcp import MCPTool, MCPToolParameter
from ..schemas.k8s import (
    PodsRequest, PodsResponse, PodInfo,
    PodLogsRequest, PodLogsResponse,
    DeploymentRequest, DeploymentResponse, DeploymentInfo,
    EventsRequest, EventsResponse, EventInfo,
)
from ..utils.k8s import (
    get_core_v1_client, get_apps_v1_client, get_events_v1_client,
    handle_k8s_api_exception, format_pod_info, format_deployment_info, format_event_info,
)
from ..utils.logging import get_logger
from ..utils.metrics import record_k8s_api_call, record_tool_call
from ..config import is_namespace_allowed

logger = get_logger(__name__)


# Get Pods Tool
get_pods_tool = MCPTool(
    name="get_pods",
    description="List pods in a namespace with optional filtering",
    parameters=[
        MCPToolParameter(
            name="namespace",
            type="string",
            description="Namespace to list pods from",
            required=True,
        ),
        MCPToolParameter(
            name="label_selector",
            type="string",
            description="Label selector for filtering pods (e.g., 'app=nginx')",
            required=False,
        ),
        MCPToolParameter(
            name="field_selector",
            type="string", 
            description="Field selector for filtering pods (e.g., 'status.phase=Running')",
            required=False,
        ),
        MCPToolParameter(
            name="limit",
            type="integer",
            description="Maximum number of pods to return (default: 100, max: 1000)",
            required=False,
            default=100,
            minimum=1,
            maximum=1000,
        ),
    ],
    returns="List of pod information including name, namespace, phase, containers, and status",
    category="kubernetes",
)


async def get_pods_handler(arguments: Dict[str, Any]) -> PodsResponse:
    """
    Handle get_pods tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        Pods response with pod information
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = PodsRequest(**arguments)
        
        # Check namespace permission
        if not is_namespace_allowed(request.namespace):
            raise ValueError(f"Namespace '{request.namespace}' is not allowed")
        
        # Get Kubernetes client
        v1 = get_core_v1_client()
        
        # Prepare list options
        list_options = {
            'limit': request.limit,
        }
        
        if request.label_selector:
            list_options['label_selector'] = request.label_selector
        
        if request.field_selector:
            list_options['field_selector'] = request.field_selector
        
        # List pods
        pods_response = v1.list_namespaced_pod(
            namespace=request.namespace,
            **list_options
        )
        
        # Format pod information
        pods = []
        for pod in pods_response.items:
            pod_info = format_pod_info(pod)
            pods.append(PodInfo(**pod_info))
        
        # Record metrics
        duration = time.time() - start_time
        record_tool_call('get_pods', True, duration)
        record_k8s_api_call('list', 'pods', True, duration)
        
        logger.info(
            "Listed pods",
            namespace=request.namespace,
            count=len(pods),
            duration=duration
        )
        
        return PodsResponse(
            namespace=request.namespace,
            pods=pods,
            total_count=len(pods),
            filtered_count=len(pods),
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_tool_call('get_pods', False, duration)
        
        logger.error(f"Failed to list pods: {e}", exc_info=True)
        raise


# Get Pod Logs Tool
get_pod_logs_tool = MCPTool(
    name="get_pod_logs",
    description="Get logs from a specific pod",
    parameters=[
        MCPToolParameter(
            name="namespace",
            type="string",
            description="Pod namespace",
            required=True,
        ),
        MCPToolParameter(
            name="pod_name",
            type="string",
            description="Pod name",
            required=True,
        ),
        MCPToolParameter(
            name="container",
            type="string",
            description="Container name (optional, uses first container if not specified)",
            required=False,
        ),
        MCPToolParameter(
            name="tail_lines",
            type="integer",
            description="Number of lines to return (default: 500, max: 10000)",
            required=False,
            default=500,
            minimum=1,
            maximum=10000,
        ),
        MCPToolParameter(
            name="follow",
            type="boolean",
            description="Follow logs (default: false)",
            required=False,
            default=False,
        ),
        MCPToolParameter(
            name="previous",
            type="boolean",
            description="Get previous container logs (default: false)",
            required=False,
            default=False,
        ),
        MCPToolParameter(
            name="timestamps",
            type="boolean",
            description="Include timestamps (default: true)",
            required=False,
            default=True,
        ),
    ],
    returns="Pod logs with metadata",
    category="kubernetes",
)


async def get_pod_logs_handler(arguments: Dict[str, Any]) -> PodLogsResponse:
    """
    Handle get_pod_logs tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        Pod logs response
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = PodLogsRequest(**arguments)
        
        # Check namespace permission
        if not is_namespace_allowed(request.namespace):
            raise ValueError(f"Namespace '{request.namespace}' is not allowed")
        
        # Get Kubernetes client
        v1 = get_core_v1_client()
        
        # Prepare log options
        log_options = {
            'tail_lines': request.tail_lines,
            'follow': request.follow,
            'previous': request.previous,
            'timestamps': request.timestamps,
        }
        
        if request.container:
            log_options['container'] = request.container
        
        # Get pod logs
        logs = v1.read_namespaced_pod_log(
            name=request.pod_name,
            namespace=request.namespace,
            **log_options
        )
        
        # Split logs into lines
        log_lines = logs.split('\n') if logs else []
        
        # Record metrics
        duration = time.time() - start_time
        record_tool_call('get_pod_logs', True, duration)
        record_k8s_api_call('read', 'pods/log', True, duration)
        
        logger.info(
            "Retrieved pod logs",
            namespace=request.namespace,
            pod_name=request.pod_name,
            lines=len(log_lines),
            duration=duration
        )
        
        return PodLogsResponse(
            namespace=request.namespace,
            pod_name=request.pod_name,
            container=request.container,
            logs=log_lines,
            total_lines=len(log_lines),
            truncated=len(log_lines) >= request.tail_lines,
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_tool_call('get_pod_logs', False, duration)
        
        logger.error(f"Failed to get pod logs: {e}", exc_info=True)
        raise


# Describe Deployment Tool
describe_deployment_tool = MCPTool(
    name="describe_deployment",
    description="Get detailed information about a deployment",
    parameters=[
        MCPToolParameter(
            name="namespace",
            type="string",
            description="Deployment namespace",
            required=True,
        ),
        MCPToolParameter(
            name="name",
            type="string",
            description="Deployment name",
            required=True,
        ),
    ],
    returns="Deployment information including replicas, conditions, and image versions",
    category="kubernetes",
)


async def describe_deployment_handler(arguments: Dict[str, Any]) -> DeploymentResponse:
    """
    Handle describe_deployment tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        Deployment response
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = DeploymentRequest(**arguments)
        
        # Check namespace permission
        if not is_namespace_allowed(request.namespace):
            raise ValueError(f"Namespace '{request.namespace}' is not allowed")
        
        # Get Kubernetes client
        apps_v1 = get_apps_v1_client()
        
        # Get deployment
        deployment = apps_v1.read_namespaced_deployment(
            name=request.name,
            namespace=request.namespace
        )
        
        # Format deployment information
        deployment_info = format_deployment_info(deployment)
        deployment_obj = DeploymentInfo(**deployment_info)
        
        # Record metrics
        duration = time.time() - start_time
        record_tool_call('describe_deployment', True, duration)
        record_k8s_api_call('read', 'deployments', True, duration)
        
        logger.info(
            "Described deployment",
            namespace=request.namespace,
            name=request.name,
            duration=duration
        )
        
        return DeploymentResponse(
            deployment=deployment_obj,
            exists=True,
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_tool_call('describe_deployment', False, duration)
        
        # Check if deployment doesn't exist
        if hasattr(e, 'status') and e.status == 404:
            return DeploymentResponse(
                deployment=None,
                exists=False,
            )
        
        logger.error(f"Failed to describe deployment: {e}", exc_info=True)
        raise


# Get Events Tool
get_events_tool = MCPTool(
    name="get_events",
    description="List events in a namespace with optional filtering",
    parameters=[
        MCPToolParameter(
            name="namespace",
            type="string",
            description="Namespace to list events from (optional, lists all namespaces if not specified)",
            required=False,
        ),
        MCPToolParameter(
            name="kind",
            type="string",
            description="Resource kind to filter events (Pod, Deployment, Service, etc.)",
            required=False,
        ),
        MCPToolParameter(
            name="name",
            type="string",
            description="Resource name to filter events",
            required=False,
        ),
        MCPToolParameter(
            name="limit",
            type="integer",
            description="Maximum number of events to return (default: 100, max: 1000)",
            required=False,
            default=100,
            minimum=1,
            maximum=1000,
        ),
    ],
    returns="List of events with type, reason, message, and timestamps",
    category="kubernetes",
)


async def get_events_handler(arguments: Dict[str, Any]) -> EventsResponse:
    """
    Handle get_events tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        Events response
    """
    start_time = time.time()
    
    try:
        # Validate arguments
        request = EventsRequest(**arguments)
        
        # Check namespace permission if specified
        if request.namespace and not is_namespace_allowed(request.namespace):
            raise ValueError(f"Namespace '{request.namespace}' is not allowed")
        
        # Get Kubernetes client
        events_v1 = get_events_v1_client()
        
        # Prepare list options
        list_options = {
            'limit': request.limit,
        }
        
        if request.kind:
            list_options['field_selector'] = f'involvedObject.kind={request.kind}'
        
        if request.name:
            field_selector = list_options.get('field_selector', '')
            if field_selector:
                field_selector += f',involvedObject.name={request.name}'
            else:
                field_selector = f'involvedObject.name={request.name}'
            list_options['field_selector'] = field_selector
        
        # List events with error handling for malformed events
        try:
            if request.namespace:
                events_response = events_v1.list_namespaced_event(
                    namespace=request.namespace,
                    **list_options
                )
            else:
                events_response = events_v1.list_event_for_all_namespaces(
                    **list_options
                )
        except ValueError as e:
            if "event_time" in str(e):
                # Handle malformed events by filtering them out
                logger.warning(f"Some events have malformed timestamps, filtering them out: {e}")
                # Return empty events list for now
                events_response = type('EventsResponse', (), {
                    'items': [],
                    'metadata': type('Metadata', (), {'total_count': 0})()
                })()
            else:
                raise
        
        # Format event information
        events = []
        for event in events_response.items:
            event_info = format_event_info(event)
            events.append(EventInfo(**event_info))
        
        # Record metrics
        duration = time.time() - start_time
        record_tool_call('get_events', True, duration)
        record_k8s_api_call('list', 'events', True, duration)
        
        logger.info(
            "Listed events",
            namespace=request.namespace,
            count=len(events),
            duration=duration
        )
        
        return EventsResponse(
            namespace=request.namespace,
            kind=request.kind,
            name=request.name,
            events=events,
            total_count=len(events),
            filtered_count=len(events),
        )
        
    except Exception as e:
        duration = time.time() - start_time
        record_tool_call('get_events', False, duration)
        
        logger.error(f"Failed to list events: {e}", exc_info=True)
        raise
