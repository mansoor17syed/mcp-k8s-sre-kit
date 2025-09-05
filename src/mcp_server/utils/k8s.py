"""
Kubernetes utilities for the K8s MCP Server.

This module provides Kubernetes client configuration and helper functions
for interacting with the Kubernetes API.
"""

import os
from typing import Optional, Dict, Any
from kubernetes import client, config
from kubernetes.client.rest import ApiException

from .logging import get_logger

logger = get_logger(__name__)


def get_k8s_config() -> Optional[str]:
    """
    Get Kubernetes configuration path.
    
    Returns:
        Path to kubeconfig file or None if using in-cluster config
    """
    # Check for in-cluster configuration
    if os.path.exists('/var/run/secrets/kubernetes.io/serviceaccount/token'):
        return None
    
    # Check for kubeconfig environment variable
    kubeconfig = os.environ.get('KUBECONFIG')
    if kubeconfig and os.path.exists(kubeconfig):
        return kubeconfig
    
    # Check for default kubeconfig location
    default_kubeconfig = os.path.expanduser('~/.kube/config')
    if os.path.exists(default_kubeconfig):
        return default_kubeconfig
    
    return None


def get_k8s_client() -> client.ApiClient:
    """
    Get configured Kubernetes API client.
    
    Returns:
        Configured Kubernetes API client
        
    Raises:
        Exception: If Kubernetes configuration cannot be loaded
    """
    try:
        # Try in-cluster configuration first
        if os.path.exists('/var/run/secrets/kubernetes.io/serviceaccount/token'):
            logger.info("Using in-cluster Kubernetes configuration")
            config.load_incluster_config()
        else:
            # Try kubeconfig
            kubeconfig_path = get_k8s_config()
            if kubeconfig_path:
                logger.info(f"Using kubeconfig: {kubeconfig_path}")
                config.load_kube_config(config_file=kubeconfig_path)
            else:
                logger.info("Using default kubeconfig")
                config.load_kube_config()
        
        return client.ApiClient()
        
    except Exception as e:
        logger.error(f"Failed to load Kubernetes configuration: {e}")
        raise Exception(f"Failed to load Kubernetes configuration: {e}")


def get_core_v1_client() -> client.CoreV1Api:
    """
    Get Core V1 API client.
    
    Returns:
        Core V1 API client
    """
    api_client = get_k8s_client()
    return client.CoreV1Api(api_client)


def get_apps_v1_client() -> client.AppsV1Api:
    """
    Get Apps V1 API client.
    
    Returns:
        Apps V1 API client
    """
    api_client = get_k8s_client()
    return client.AppsV1Api(api_client)


def get_events_v1_client() -> client.EventsV1Api:
    """
    Get Events V1 API client.
    
    Returns:
        Events V1 API client
    """
    api_client = get_k8s_client()
    return client.EventsV1Api(api_client)


def handle_k8s_api_exception(e: ApiException) -> Dict[str, Any]:
    """
    Handle Kubernetes API exceptions and return structured error information.
    
    Args:
        e: Kubernetes API exception
        
    Returns:
        Dictionary with error information
    """
    error_info = {
        'status': e.status,
        'reason': e.reason,
        'message': str(e),
    }
    
    if e.status == 404:
        error_info['error_type'] = 'not_found'
        error_info['message'] = 'Resource not found'
    elif e.status == 403:
        error_info['error_type'] = 'forbidden'
        error_info['message'] = 'Access forbidden - check RBAC permissions'
    elif e.status == 401:
        error_info['error_type'] = 'unauthorized'
        error_info['message'] = 'Authentication required'
    elif e.status == 500:
        error_info['error_type'] = 'server_error'
        error_info['message'] = 'Kubernetes API server error'
    else:
        error_info['error_type'] = 'api_error'
    
    return error_info


def format_pod_info(pod) -> Dict[str, Any]:
    """
    Format pod information for MCP response.
    
    Args:
        pod: Kubernetes pod object
        
    Returns:
        Formatted pod information
    """
    # Calculate container states
    containers = []
    ready_containers = 0
    total_restarts = 0
    
    for container in pod.spec.containers:
        container_status = None
        for status in pod.status.container_statuses or []:
            if status.name == container.name:
                container_status = status
                break
        
        if container_status:
            state = "unknown"
            if container_status.state.running:
                state = "running"
            elif container_status.state.waiting:
                state = "waiting"
            elif container_status.state.terminated:
                state = "terminated"
            
            containers.append({
                'name': container.name,
                'image': container.image,
                'state': state,
                'ready': container_status.ready,
                'restart_count': container_status.restart_count,
            })
            
            if container_status.ready:
                ready_containers += 1
            
            total_restarts += container_status.restart_count
    
    # Calculate age
    age = "unknown"
    if pod.metadata.creation_timestamp:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        age_delta = now - pod.metadata.creation_timestamp
        if age_delta.days > 0:
            age = f"{age_delta.days}d"
        elif age_delta.seconds > 3600:
            age = f"{age_delta.seconds // 3600}h"
        elif age_delta.seconds > 60:
            age = f"{age_delta.seconds // 60}m"
        else:
            age = f"{age_delta.seconds}s"
    
    return {
        'name': pod.metadata.name,
        'namespace': pod.metadata.namespace,
        'phase': pod.status.phase.lower(),
        'node_name': pod.spec.node_name,
        'creation_timestamp': pod.metadata.creation_timestamp,
        'labels': pod.metadata.labels or {},
        'annotations': pod.metadata.annotations or {},
        'containers': containers,
        'restart_count': total_restarts,
        'ready_containers': ready_containers,
        'total_containers': len(pod.spec.containers),
        'age': age,
    }


def format_deployment_info(deployment) -> Dict[str, Any]:
    """
    Format deployment information for MCP response.
    
    Args:
        deployment: Kubernetes deployment object
        
    Returns:
        Formatted deployment information
    """
    # Get image versions
    image_versions = []
    for container in deployment.spec.template.spec.containers:
        image_versions.append(container.image)
    
    # Get conditions
    conditions = []
    for condition in deployment.status.conditions or []:
        conditions.append({
            'type': condition.type,
            'status': condition.status,
            'reason': condition.reason,
            'message': condition.message,
            'last_transition_time': condition.last_transition_time,
        })
    
    # Calculate age
    age = "unknown"
    if deployment.metadata.creation_timestamp:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        age_delta = now - deployment.metadata.creation_timestamp
        if age_delta.days > 0:
            age = f"{age_delta.days}d"
        elif age_delta.seconds > 3600:
            age = f"{age_delta.seconds // 3600}h"
        elif age_delta.seconds > 60:
            age = f"{age_delta.seconds // 60}m"
        else:
            age = f"{age_delta.seconds}s"
    
    return {
        'name': deployment.metadata.name,
        'namespace': deployment.metadata.namespace,
        'replicas': deployment.spec.replicas or 0,
        'ready_replicas': deployment.status.ready_replicas or 0,
        'available_replicas': deployment.status.available_replicas or 0,
        'updated_replicas': deployment.status.updated_replicas or 0,
        'conditions': conditions,
        'strategy': deployment.spec.strategy.type if deployment.spec.strategy else "unknown",
        'image_versions': image_versions,
        'last_rollout': deployment.status.conditions[0].last_transition_time if deployment.status.conditions else None,
        'age': age,
        'labels': deployment.metadata.labels or {},
        'annotations': deployment.metadata.annotations or {},
    }


def format_event_info(event) -> Dict[str, Any]:
    """
    Format event information for MCP response.
    
    Args:
        event: Kubernetes event object
        
    Returns:
        Formatted event information
    """
    return {
        'name': event.metadata.name,
        'namespace': event.metadata.namespace,
        'type': event.type.lower(),
        'reason': event.reason,
        'message': event.note,
        'count': event.count or 1,
        'first_timestamp': event.first_timestamp,
        'last_timestamp': event.event_time or event.first_timestamp,
        'involved_object': {
            'kind': event.regarding.kind if event.regarding else 'Unknown',
            'name': event.regarding.name if event.regarding else 'Unknown',
            'namespace': event.regarding.namespace if event.regarding else 'Unknown',
        },
        'source': {
            'component': event.reporting_controller or 'Unknown',
            'instance': event.reporting_instance or 'Unknown',
        },
    }
