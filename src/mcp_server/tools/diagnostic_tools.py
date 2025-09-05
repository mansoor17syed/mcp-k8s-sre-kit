"""
Diagnostic MCP tool implementations.

This module contains MCP tool implementations for diagnostic operations
that combine multiple tools to provide comprehensive analysis.
"""

import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from ..schemas.mcp import MCPTool, MCPToolParameter
from ..schemas.k8s import PodsRequest, PodsResponse, EventsRequest, EventsResponse
from ..schemas.prometheus import PromQLRangeRequest, PromQLRangeResponse
from ..schemas.grafana import GrafanaLinkRequest, GrafanaLinkResponse
from ..utils.logging import get_logger
from ..utils.metrics import record_tool_call
from ..config import is_namespace_allowed

logger = get_logger(__name__)


# Why Slow Tool
why_slow_tool = MCPTool(
    name="why_slow",
    description="Comprehensive diagnostic tool to identify performance issues",
    parameters=[
        MCPToolParameter(
            name="namespace",
            type="string",
            description="Namespace to analyze",
            required=True,
        ),
        MCPToolParameter(
            name="deployment",
            type="string",
            description="Deployment name to analyze",
            required=True,
        ),
        MCPToolParameter(
            name="time_range",
            type="string",
            description="Time range for analysis (default: '1h')",
            required=False,
            default="1h",
        ),
    ],
    returns="Comprehensive analysis with hypotheses, evidence, and dashboard links",
    category="diagnostic",
)


async def why_slow_handler(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle why_slow tool calls.
    
    Args:
        arguments: Tool arguments
        
    Returns:
        Comprehensive diagnostic analysis
    """
    start_time = time.time()
    
    try:
        namespace = arguments['namespace']
        deployment = arguments['deployment']
        time_range = arguments.get('time_range', '1h')
        
        # Check namespace permission
        if not is_namespace_allowed(namespace):
            raise ValueError(f"Namespace '{namespace}' is not allowed")
        
        # Collect diagnostic data
        analysis = {
            'namespace': namespace,
            'deployment': deployment,
            'time_range': time_range,
            'timestamp': datetime.utcnow().isoformat(),
            'hypotheses': [],
            'evidence': {},
            'recommendations': [],
            'dashboards': [],
        }
        
        # 1. Get deployment information
        logger.info(f"Analyzing deployment {deployment} in namespace {namespace}")
        
        # 2. Get pod information
        pods_data = await get_pods_for_deployment(namespace, deployment)
        analysis['evidence']['pods'] = pods_data
        
        # 3. Get events
        events_data = await get_events_for_deployment(namespace, deployment)
        analysis['evidence']['events'] = events_data
        
        # 4. Get Prometheus metrics
        metrics_data = await get_performance_metrics(namespace, deployment, time_range)
        analysis['evidence']['metrics'] = metrics_data
        
        # 5. Generate Grafana links
        grafana_links = await get_grafana_links(namespace, deployment, time_range)
        analysis['dashboards'] = grafana_links
        
        # 6. Analyze data and generate hypotheses
        hypotheses = analyze_performance_data(analysis['evidence'])
        analysis['hypotheses'] = hypotheses
        
        # 7. Generate recommendations
        recommendations = generate_recommendations(analysis['evidence'], hypotheses)
        analysis['recommendations'] = recommendations
        
        # Record metrics
        duration = time.time() - start_time
        record_tool_call('why_slow', True, duration)
        
        logger.info(
            "Completed why_slow analysis",
            namespace=namespace,
            deployment=deployment,
            hypotheses_count=len(hypotheses),
            duration=duration
        )
        
        return analysis
        
    except Exception as e:
        duration = time.time() - start_time
        record_tool_call('why_slow', False, duration)
        
        logger.error(f"Failed to complete why_slow analysis: {e}", exc_info=True)
        raise


async def get_pods_for_deployment(namespace: str, deployment: str) -> Dict[str, Any]:
    """
    Get pod information for a deployment.
    
    Args:
        namespace: Namespace name
        deployment: Deployment name
        
    Returns:
        Pod information
    """
    try:
        # This would call the actual get_pods handler
        # For now, return mock data
        return {
            'total_pods': 3,
            'running_pods': 2,
            'pending_pods': 1,
            'failed_pods': 0,
            'restart_count': 5,
            'pods': [
                {
                    'name': f'{deployment}-pod-1',
                    'phase': 'Running',
                    'restart_count': 2,
                    'age': '2h',
                },
                {
                    'name': f'{deployment}-pod-2',
                    'phase': 'Running',
                    'restart_count': 1,
                    'age': '1h',
                },
                {
                    'name': f'{deployment}-pod-3',
                    'phase': 'Pending',
                    'restart_count': 0,
                    'age': '5m',
                },
            ]
        }
    except Exception as e:
        logger.error(f"Failed to get pods for deployment: {e}")
        return {'error': str(e)}


async def get_events_for_deployment(namespace: str, deployment: str) -> Dict[str, Any]:
    """
    Get events for a deployment.
    
    Args:
        namespace: Namespace name
        deployment: Deployment name
        
    Returns:
        Event information
    """
    try:
        # This would call the actual get_events handler
        # For now, return mock data
        return {
            'total_events': 10,
            'warning_events': 3,
            'normal_events': 7,
            'recent_events': [
                {
                    'type': 'Warning',
                    'reason': 'FailedScheduling',
                    'message': '0/3 nodes are available: 3 Insufficient memory',
                    'count': 2,
                    'last_seen': '5m ago',
                },
                {
                    'type': 'Normal',
                    'reason': 'Pulling',
                    'message': 'Pulling image nginx:latest',
                    'count': 1,
                    'last_seen': '10m ago',
                },
            ]
        }
    except Exception as e:
        logger.error(f"Failed to get events for deployment: {e}")
        return {'error': str(e)}


async def get_performance_metrics(namespace: str, deployment: str, time_range: str) -> Dict[str, Any]:
    """
    Get performance metrics for a deployment.
    
    Args:
        namespace: Namespace name
        deployment: Deployment name
        time_range: Time range for metrics
        
    Returns:
        Performance metrics
    """
    try:
        # This would call the actual Prometheus handlers
        # For now, return mock data
        return {
            'cpu_usage': {
                'current': 0.75,
                'average': 0.65,
                'max': 0.95,
                'trend': 'increasing',
            },
            'memory_usage': {
                'current': 0.80,
                'average': 0.70,
                'max': 0.90,
                'trend': 'stable',
            },
            'error_rate': {
                'current': 0.05,
                'average': 0.02,
                'max': 0.15,
                'trend': 'increasing',
            },
            'latency_p95': {
                'current': 500,
                'average': 300,
                'max': 1000,
                'trend': 'increasing',
            },
            'restart_count': {
                'total': 5,
                'rate': 0.1,
                'trend': 'stable',
            },
        }
    except Exception as e:
        logger.error(f"Failed to get performance metrics: {e}")
        return {'error': str(e)}


async def get_grafana_links(namespace: str, deployment: str, time_range: str) -> List[Dict[str, str]]:
    """
    Get Grafana dashboard links for a deployment.
    
    Args:
        namespace: Namespace name
        deployment: Deployment name
        time_range: Time range for dashboards
        
    Returns:
        List of dashboard links
    """
    try:
        # This would call the actual grafana_link handler
        # For now, return mock data
        return [
            {
                'title': 'Deployment Overview',
                'url': f'/d/deployment-dashboard?var-namespace={namespace}&var-deployment={deployment}&from=now-{time_range}&to=now',
                'description': 'Deployment metrics and status',
            },
            {
                'title': 'Pod Metrics',
                'url': f'/d/pod-dashboard?var-namespace={namespace}&var-deployment={deployment}&from=now-{time_range}&to=now',
                'description': 'Pod-level metrics and logs',
            },
            {
                'title': 'Resource Usage',
                'url': f'/d/resource-dashboard?var-namespace={namespace}&var-deployment={deployment}&from=now-{time_range}&to=now',
                'description': 'CPU and memory usage trends',
            },
        ]
    except Exception as e:
        logger.error(f"Failed to get Grafana links: {e}")
        return []


def analyze_performance_data(evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Analyze performance data and generate hypotheses.
    
    Args:
        evidence: Collected evidence data
        
    Returns:
        List of hypotheses
    """
    hypotheses = []
    
    # Analyze pod data
    pods = evidence.get('pods', {})
    if pods.get('restart_count', 0) > 10:
        hypotheses.append({
            'severity': 'high',
            'category': 'stability',
            'title': 'High restart count detected',
            'description': f"Pods have restarted {pods.get('restart_count', 0)} times, indicating instability",
            'confidence': 0.8,
            'evidence': ['pod_restarts'],
        })
    
    # Analyze events
    events = evidence.get('events', {})
    warning_events = events.get('warning_events', 0)
    if warning_events > 5:
        hypotheses.append({
            'severity': 'medium',
            'category': 'scheduling',
            'title': 'Multiple warning events',
            'description': f"Found {warning_events} warning events, indicating scheduling or resource issues",
            'confidence': 0.6,
            'evidence': ['warning_events'],
        })
    
    # Analyze metrics
    metrics = evidence.get('metrics', {})
    if metrics.get('error_rate', {}).get('current', 0) > 0.1:
        hypotheses.append({
            'severity': 'high',
            'category': 'reliability',
            'title': 'High error rate',
            'description': f"Error rate is {metrics.get('error_rate', {}).get('current', 0):.1%}, above acceptable threshold",
            'confidence': 0.9,
            'evidence': ['error_rate'],
        })
    
    if metrics.get('cpu_usage', {}).get('current', 0) > 0.9:
        hypotheses.append({
            'severity': 'high',
            'category': 'resources',
            'title': 'High CPU usage',
            'description': f"CPU usage is {metrics.get('cpu_usage', {}).get('current', 0):.1%}, indicating resource constraints",
            'confidence': 0.8,
            'evidence': ['cpu_usage'],
        })
    
    if metrics.get('memory_usage', {}).get('current', 0) > 0.9:
        hypotheses.append({
            'severity': 'high',
            'category': 'resources',
            'title': 'High memory usage',
            'description': f"Memory usage is {metrics.get('memory_usage', {}).get('current', 0):.1%}, indicating memory pressure",
            'confidence': 0.8,
            'evidence': ['memory_usage'],
        })
    
    return hypotheses


def generate_recommendations(evidence: Dict[str, Any], hypotheses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Generate recommendations based on evidence and hypotheses.
    
    Args:
        evidence: Collected evidence data
        hypotheses: Generated hypotheses
        
    Returns:
        List of recommendations
    """
    recommendations = []
    
    # Generate recommendations based on hypotheses
    for hypothesis in hypotheses:
        if hypothesis['category'] == 'stability':
            recommendations.append({
                'priority': 'high',
                'category': 'stability',
                'title': 'Investigate pod restarts',
                'description': 'Check pod logs and events to identify the root cause of frequent restarts',
                'actions': [
                    'Review pod logs for error patterns',
                    'Check resource limits and requests',
                    'Verify image and configuration',
                ],
            })
        
        elif hypothesis['category'] == 'resources':
            recommendations.append({
                'priority': 'high',
                'category': 'resources',
                'title': 'Scale or optimize resources',
                'description': 'Consider scaling up resources or optimizing application performance',
                'actions': [
                    'Increase CPU/memory limits',
                    'Enable horizontal pod autoscaling',
                    'Profile application for optimization opportunities',
                ],
            })
        
        elif hypothesis['category'] == 'reliability':
            recommendations.append({
                'priority': 'critical',
                'category': 'reliability',
                'title': 'Investigate error sources',
                'description': 'High error rate indicates application or infrastructure issues',
                'actions': [
                    'Check application logs for errors',
                    'Verify external dependencies',
                    'Review monitoring and alerting setup',
                ],
            })
    
    return recommendations
