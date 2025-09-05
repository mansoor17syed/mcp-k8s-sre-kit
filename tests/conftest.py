"""
Pytest configuration and fixtures for the K8s MCP Server tests.

This module provides common fixtures and configuration for all test modules.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from fastapi.testclient import TestClient

from src.mcp_server.main import app
from src.mcp_server.config import Settings


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
def test_settings():
    """Create test settings."""
    return Settings(
        host="0.0.0.0",
        port=8000,
        debug=True,
        log_level="DEBUG",
        prometheus_url="http://localhost:9090",
        grafana_url="http://localhost:3000",
        namespace_allowlist=["default", "kube-system", "monitoring"],
        tool_allowlist=[
            "get_pods",
            "get_pod_logs",
            "describe_deployment",
            "get_events",
            "promql_instant",
            "promql_range",
            "grafana_link",
            "why_slow"
        ],
    )


@pytest.fixture
def mock_k8s_client():
    """Create a mock Kubernetes client."""
    mock_client = Mock()
    mock_client.list_namespaced_pod = AsyncMock()
    mock_client.read_namespaced_pod_log = AsyncMock()
    mock_client.list_namespaced_event = AsyncMock()
    return mock_client


@pytest.fixture
def mock_prometheus_response():
    """Create a mock Prometheus response."""
    return {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [
                {
                    "metric": {"__name__": "up", "job": "prometheus"},
                    "value": [1640995200, "1"]
                }
            ]
        }
    }


@pytest.fixture
def mock_grafana_response():
    """Create a mock Grafana response."""
    return {
        "uid": "test-dashboard",
        "title": "Test Dashboard",
        "url": "http://localhost:3000/d/test-dashboard",
        "description": "Test dashboard for development"
    }


@pytest.fixture
def sample_pod_data():
    """Create sample pod data for testing."""
    return {
        "name": "nginx-pod-123",
        "namespace": "default",
        "phase": "Running",
        "node_name": "worker-1",
        "creation_timestamp": "2024-01-01T00:00:00Z",
        "labels": {"app": "nginx", "version": "1.21"},
        "annotations": {},
        "containers": [
            {
                "name": "nginx",
                "image": "nginx:1.21",
                "state": "running",
                "ready": True,
                "restart_count": 0
            }
        ],
        "restart_count": 0,
        "ready_containers": 1,
        "total_containers": 1,
        "age": "1h"
    }


@pytest.fixture
def sample_deployment_data():
    """Create sample deployment data for testing."""
    return {
        "name": "nginx-deployment",
        "namespace": "default",
        "replicas": 3,
        "ready_replicas": 3,
        "available_replicas": 3,
        "updated_replicas": 3,
        "conditions": [
            {
                "type": "Available",
                "status": "True",
                "reason": "MinimumReplicasAvailable",
                "message": "Deployment has minimum availability"
            }
        ],
        "strategy": "RollingUpdate",
        "image_versions": ["nginx:1.21"],
        "last_rollout": "2024-01-01T00:00:00Z",
        "age": "1h",
        "labels": {"app": "nginx"},
        "annotations": {}
    }


@pytest.fixture
def sample_event_data():
    """Create sample event data for testing."""
    return {
        "name": "nginx-pod-123.1234567890",
        "namespace": "default",
        "type": "Normal",
        "reason": "Pulled",
        "message": "Successfully pulled image nginx:1.21",
        "count": 1,
        "first_timestamp": "2024-01-01T00:00:00Z",
        "last_timestamp": "2024-01-01T00:00:00Z",
        "involved_object": {
            "kind": "Pod",
            "name": "nginx-pod-123",
            "namespace": "default"
        },
        "source": {
            "component": "kubelet",
            "instance": "worker-1"
        }
    }
