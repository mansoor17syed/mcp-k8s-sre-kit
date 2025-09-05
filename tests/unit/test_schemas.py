"""
Unit tests for Pydantic schemas.

This module tests all the Pydantic models used in the MCP server
for proper validation and serialization.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from src.mcp_server.schemas.k8s import (
    PodInfo, PodLogsRequest, PodLogsResponse,
    DeploymentInfo, EventInfo, PodsRequest, PodsResponse
)
from src.mcp_server.schemas.prometheus import (
    PromQLRequest, PromQLResponse, PromQLResult,
    PromQLRangeRequest, PromQLRangeResponse
)
from src.mcp_server.schemas.grafana import (
    GrafanaLinkRequest, GrafanaLinkResponse, GrafanaDashboard
)
from src.mcp_server.schemas.mcp import (
    MCPTool, MCPToolCall, MCPToolResult, MCPToolCatalog
)


class TestK8sSchemas:
    """Test Kubernetes-related schemas."""
    
    def test_pod_info_validation(self):
        """Test PodInfo schema validation."""
        # Valid pod info
        pod_data = {
            "name": "nginx-pod",
            "namespace": "default",
            "phase": "Running",
            "node_name": "worker-1",
            "creation_timestamp": datetime.utcnow(),
            "labels": {"app": "nginx"},
            "annotations": {},
            "containers": [],
            "restart_count": 0,
            "ready_containers": 1,
            "total_containers": 1,
            "age": "1h"
        }
        
        pod = PodInfo(**pod_data)
        assert pod.name == "nginx-pod"
        assert pod.phase == "running"  # Should be lowercase
        assert pod.namespace == "default"
    
    def test_pod_logs_request_validation(self):
        """Test PodLogsRequest schema validation."""
        # Valid request
        request_data = {
            "namespace": "default",
            "pod_name": "nginx-pod",
            "tail_lines": 100
        }
        
        request = PodLogsRequest(**request_data)
        assert request.namespace == "default"
        assert request.pod_name == "nginx-pod"
        assert request.tail_lines == 100
        
        # Test default values
        request_data_minimal = {
            "namespace": "default",
            "pod_name": "nginx-pod"
        }
        
        request_minimal = PodLogsRequest(**request_data_minimal)
        assert request_minimal.tail_lines == 500  # Default value
        assert request_minimal.follow is False
        assert request_minimal.timestamps is True
    
    def test_pod_logs_request_invalid_namespace(self):
        """Test PodLogsRequest with invalid namespace."""
        with pytest.raises(ValidationError):
            PodLogsRequest(
                namespace="",  # Empty namespace
                pod_name="nginx-pod"
            )
    
    def test_pod_logs_request_invalid_tail_lines(self):
        """Test PodLogsRequest with invalid tail_lines."""
        with pytest.raises(ValidationError):
            PodLogsRequest(
                namespace="default",
                pod_name="nginx-pod",
                tail_lines=10001  # Exceeds maximum
            )


class TestPrometheusSchemas:
    """Test Prometheus-related schemas."""
    
    def test_promql_request_validation(self):
        """Test PromQLRequest schema validation."""
        # Valid request
        request_data = {
            "query": "up"
        }
        
        request = PromQLRequest(**request_data)
        assert request.query == "up"
        assert request.time is None
        
        # With time
        now = datetime.utcnow()
        request_data_with_time = {
            "query": "up",
            "time": now
        }
        
        request_with_time = PromQLRequest(**request_data_with_time)
        assert request_with_time.time == now
    
    def test_promql_request_invalid_query(self):
        """Test PromQLRequest with invalid query."""
        with pytest.raises(ValidationError):
            PromQLRequest(query="")  # Empty query
        
        with pytest.raises(ValidationError):
            PromQLRequest(query="eval('malicious_code')")  # Dangerous function
    
    def test_promql_range_request_validation(self):
        """Test PromQLRangeRequest schema validation."""
        start = datetime.utcnow()
        end = datetime.utcnow()
        
        request_data = {
            "query": "up",
            "start": start,
            "end": end,
            "step": "15s"
        }
        
        request = PromQLRangeRequest(**request_data)
        assert request.query == "up"
        assert request.start == start
        assert request.end == end
        assert request.step == "15s"
    
    def test_promql_range_request_invalid_time_range(self):
        """Test PromQLRangeRequest with invalid time range."""
        start = datetime.utcnow()
        end = start  # Same time
        
        with pytest.raises(ValidationError):
            PromQLRangeRequest(
                query="up",
                start=start,
                end=end
            )


class TestGrafanaSchemas:
    """Test Grafana-related schemas."""
    
    def test_grafana_link_request_validation(self):
        """Test GrafanaLinkRequest schema validation."""
        request_data = {
            "kind": "Pod",
            "namespace": "default",
            "name": "nginx-pod"
        }
        
        request = GrafanaLinkRequest(**request_data)
        assert request.kind == "Pod"
        assert request.namespace == "default"
        assert request.name == "nginx-pod"
        assert request.time_range == "1h"  # Default value
    
    def test_grafana_link_request_invalid_kind(self):
        """Test GrafanaLinkRequest with invalid kind."""
        with pytest.raises(ValidationError):
            GrafanaLinkRequest(
                kind="InvalidKind",
                namespace="default",
                name="nginx-pod"
            )
    
    def test_grafana_dashboard_validation(self):
        """Test GrafanaDashboard schema validation."""
        dashboard_data = {
            "uid": "test-dashboard",
            "title": "Test Dashboard",
            "url": "http://localhost:3000/d/test-dashboard",
            "version": 1
        }
        
        dashboard = GrafanaDashboard(**dashboard_data)
        assert dashboard.uid == "test-dashboard"
        assert dashboard.title == "Test Dashboard"
        assert dashboard.url == "http://localhost:3000/d/test-dashboard"
        assert dashboard.version == 1


class TestMCPSchemas:
    """Test MCP-related schemas."""
    
    def test_mcp_tool_validation(self):
        """Test MCPTool schema validation."""
        tool_data = {
            "name": "test_tool",
            "description": "A test tool",
            "parameters": [],
            "returns": "Test result"
        }
        
        tool = MCPTool(**tool_data)
        assert tool.name == "test_tool"
        assert tool.description == "A test tool"
        assert tool.category == "general"  # Default value
        assert tool.enabled is True  # Default value
    
    def test_mcp_tool_call_validation(self):
        """Test MCPToolCall schema validation."""
        call_data = {
            "tool": "test_tool",
            "arguments": {"param1": "value1"}
        }
        
        call = MCPToolCall(**call_data)
        assert call.tool == "test_tool"
        assert call.arguments == {"param1": "value1"}
        assert call.timeout == 30  # Default value
    
    def test_mcp_tool_result_validation(self):
        """Test MCPToolResult schema validation."""
        result_data = {
            "success": True,
            "result": {"data": "test"},
            "execution_time": 1.5
        }
        
        result = MCPToolResult(**result_data)
        assert result.success is True
        assert result.result == {"data": "test"}
        assert result.execution_time == 1.5
        assert result.error is None
        assert result.error_code is None
    
    def test_mcp_tool_catalog_validation(self):
        """Test MCPToolCatalog schema validation."""
        catalog_data = {
            "tools": [],
            "server_name": "Test Server",
            "server_version": "1.0.0",
            "protocol_version": "1.0.0",
            "capabilities": {}
        }
        
        catalog = MCPToolCatalog(**catalog_data)
        assert catalog.tools == []
        assert catalog.server_name == "Test Server"
        assert catalog.server_version == "1.0.0"
        assert catalog.protocol_version == "1.0.0"
