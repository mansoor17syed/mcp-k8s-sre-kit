# MCP Server Complete Implementation Guide

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [What is MCP (Model Context Protocol)?](#what-is-mcp-model-context-protocol)
3. [Project Architecture](#project-architecture)
4. [Technical Implementation](#technical-implementation)
5. [Real-World Use Cases](#real-world-use-cases)
6. [Why MCP vs Traditional Scripts](#why-mcp-vs-traditional-scripts)
7. [AI Agent Integration Flow](#ai-agent-integration-flow)
8. [Security and Best Practices](#security-and-best-practices)
9. [Learning Outcomes](#learning-outcomes)
10. [Future Roadmap](#future-roadmap)
11. [Troubleshooting Guide](#troubleshooting-guide)
12. [API Reference](#api-reference)

---

## Executive Summary

This project implements a **production-ready MCP (Model Context Protocol) server** that enables AI agents to safely and securely interact with Kubernetes, Prometheus, and Grafana systems. The server provides a standardized interface for AI agents to query cluster resources, execute monitoring queries, and access visualization dashboards.

### Key Achievements
- ✅ **Real Kubernetes Integration** - Live pod data, logs, events
- ✅ **Real Prometheus Integration** - Live metrics and PromQL queries
- ✅ **Real Grafana Integration** - Dashboard links and visualization
- ✅ **Production-Ready Security** - RBAC, input validation, audit trails
- ✅ **Standardized Protocol** - Following MCP industry standards
- ✅ **Comprehensive Testing** - Real data validation and error handling

---

## What is MCP (Model Context Protocol)?

### Definition
**MCP is a standardized protocol that allows AI agents to safely and securely interact with external systems and data sources.** It serves as a "universal translator" between AI systems and any external infrastructure.

### The Problem MCP Solves

#### Before MCP
- AI agents had **no standardized way** to interact with systems
- Each AI tool had to be **custom-built** for each system
- **No security controls** - AI could access anything
- **No consistency** - every integration was different
- **No reusability** - tools couldn't be shared between AI systems

#### After MCP
- **Standardized protocol** - one way to connect to any system
- **Built-in security** - RBAC, permissions, validation
- **Reusable tools** - write once, use everywhere
- **Consistent interface** - same pattern for all integrations

### MCP Core Concepts

#### 1. Tools
MCP tools are standardized functions that AI agents can call to interact with external systems.

```json
{
  "name": "get_pods",
  "description": "List pods in a namespace",
  "input_schema": {
    "type": "object",
    "properties": {
      "namespace": {"type": "string"},
      "limit": {"type": "integer"}
    }
  }
}
```

#### 2. Schemas
Pydantic models that define input/output validation and documentation.

```python
class PodsRequest(BaseModel):
    namespace: str = Field(..., description="Kubernetes namespace")
    limit: int = Field(100, description="Maximum number of pods to return")
    label_selector: Optional[str] = Field(None, description="Label selector filter")
```

#### 3. Security
Built-in access controls and validation.

```python
def is_namespace_allowed(namespace: str) -> bool:
    """Check if namespace is allowed for the current user."""
    return namespace in settings.allowed_namespaces
```

---

## Project Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   AI Agent      │    │   MCP Server    │    │   K8s Cluster   │
│                 │    │                 │    │                 │
│  - ChatGPT      │◄──►│  - FastAPI      │◄──►│  - Pods         │
│  - Claude       │    │  - Pydantic     │    │  - Deployments  │
│  - Custom AI    │    │  - RBAC         │    │  - Events       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Monitoring    │
                       │                 │
                       │  - Prometheus   │
                       │  - Grafana      │
                       └─────────────────┘
```

### Component Breakdown

#### 1. MCP Server (FastAPI)
- **Main Application**: `src/mcp_server/main.py`
- **Configuration**: `src/mcp_server/config.py`
- **Schemas**: `src/mcp_server/schemas/`
- **Tools**: `src/mcp_server/tools/`
- **Utilities**: `src/mcp_server/utils/`

#### 2. Kubernetes Integration
- **API Client**: Official `kubernetes-python-client`
- **RBAC**: Namespace and resource access controls
- **Tools**: Pod listing, log retrieval, deployment inspection

#### 3. Prometheus Integration
- **HTTP Client**: `httpx` for async requests
- **Query Language**: PromQL support
- **Tools**: Instant and range queries

#### 4. Grafana Integration
- **Dashboard Links**: URL generation for visualizations
- **Authentication**: Token-based access

---

## Technical Implementation

### Project Structure

```
k8smcp/
├── src/mcp_server/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── schemas/             # Pydantic models
│   │   ├── base.py
│   │   ├── k8s.py
│   │   ├── prometheus.py
│   │   ├── grafana.py
│   │   └── mcp.py
│   ├── tools/               # MCP tool implementations
│   │   ├── k8s_tools.py
│   │   ├── prometheus_tools.py
│   │   ├── grafana_tools.py
│   │   └── diagnostic_tools.py
│   └── utils/               # Utility functions
│       ├── logging.py
│       ├── metrics.py
│       ├── validation.py
│       └── k8s_helpers.py
├── examples/                # Example configurations
├── tests/                   # Test suite
├── scripts/                 # Deployment scripts
├── requirements.txt         # Python dependencies
├── pyproject.toml          # Project configuration
├── Makefile                # Development commands
├── docker-compose.yml      # Local development
└── Dockerfile              # Containerization
```

### Core Technologies

#### 1. FastAPI
- **Purpose**: Modern, fast web framework for building APIs
- **Features**: Automatic OpenAPI docs, async support, type hints
- **Why Chosen**: Perfect for MCP server implementation

```python
@app.post("/mcp/tools/call", response_model=MCPToolResult)
async def call_tool(tool_call: MCPToolCall):
    """Call an MCP tool."""
    # Tool execution logic
```

#### 2. Pydantic
- **Purpose**: Data validation and serialization
- **Features**: Type hints, automatic validation, JSON schema generation
- **Why Chosen**: Perfect for MCP tool schemas

```python
class PodsRequest(BaseModel):
    namespace: str = Field(..., description="Kubernetes namespace")
    limit: int = Field(100, description="Maximum number of pods to return")
```

#### 3. Kubernetes Python Client
- **Purpose**: Official Python client for Kubernetes API
- **Features**: Full K8s API coverage, authentication, error handling
- **Why Chosen**: Official, maintained, comprehensive

```python
from kubernetes import client as k8s_client

def get_core_v1_client():
    """Get Kubernetes Core V1 API client."""
    config.load_kube_config()
    return k8s_client.CoreV1Api()
```

#### 4. httpx
- **Purpose**: Modern async HTTP client
- **Features**: Async support, timeout handling, error management
- **Why Chosen**: Better than requests for async operations

```python
async with httpx.AsyncClient(timeout=settings.prometheus_timeout) as client:
    response = await client.get(f"{settings.prometheus_url}/api/v1/query")
```

### Configuration Management

#### Environment Variables
```bash
# Kubernetes
KUBECONFIG_PATH=/path/to/kubeconfig
ALLOWED_NAMESPACES=default,monitoring

# Prometheus
PROMETHEUS_URL=http://localhost:9090
PROMETHEUS_TIMEOUT=30

# Grafana
GRAFANA_URL=http://localhost:3000
GRAFANA_TOKEN=your-token

# Server
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
```

#### Settings Class
```python
class Settings(BaseModel):
    # Kubernetes settings
    kubeconfig_path: str = Field(default="~/.kube/config")
    allowed_namespaces: List[str] = Field(default=["default"])
    
    # Prometheus settings
    prometheus_url: str = Field(default="http://localhost:9090")
    prometheus_timeout: int = Field(default=30)
    
    # Grafana settings
    grafana_url: str = Field(default="http://localhost:3000")
    grafana_token: Optional[str] = Field(default=None)
    
    # Server settings
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    log_level: str = Field(default="INFO")
```

---

## Real-World Use Cases

### 1. DevOps Automation

#### Scenario: Automatic Scaling
```
AI Agent: "I notice the nginx pods are using 80% CPU. 
Let me check the metrics and scale the deployment."
```

**AI Actions:**
1. Call `get_pods` → See high CPU usage
2. Call `promql_instant` → Get detailed metrics
3. Call `describe_deployment` → Check current replicas
4. **Automatically scale** the deployment

#### Implementation:
```python
# AI agent workflow
async def auto_scale_workflow():
    # 1. Check pod status
    pods_response = await call_tool("get_pods", {"namespace": "default"})
    
    # 2. Check CPU metrics
    cpu_response = await call_tool("promql_instant", {
        "query": "rate(container_cpu_usage_seconds_total[5m])"
    })
    
    # 3. Check deployment
    deployment_response = await call_tool("describe_deployment", {
        "name": "nginx-deployment",
        "namespace": "default"
    })
    
    # 4. Scale if needed
    if cpu_usage > 0.8:
        await scale_deployment("nginx-deployment", replicas=5)
```

### 2. Incident Response

#### Scenario: Pod Failure Investigation
```
AI Agent: "There's an alert about pod failures. 
Let me investigate and provide a diagnosis."
```

**AI Actions:**
1. Call `get_events` → Find error events
2. Call `get_pod_logs` → Check error logs
3. Call `promql_instant` → Check metrics
4. **Provide diagnosis** and **suggested fixes**

#### Implementation:
```python
async def incident_response_workflow():
    # 1. Get recent events
    events = await call_tool("get_events", {
        "namespace": "default",
        "limit": 50
    })
    
    # 2. Check pod logs
    logs = await call_tool("get_pod_logs", {
        "pod_name": "failing-pod",
        "namespace": "default",
        "lines": 100
    })
    
    # 3. Check metrics
    metrics = await call_tool("promql_instant", {
        "query": "kube_pod_status_phase{phase!=\"Running\"}"
    })
    
    # 4. Analyze and provide diagnosis
    diagnosis = analyze_incident(events, logs, metrics)
    return diagnosis
```

### 3. Cost Optimization

#### Scenario: Resource Usage Analysis
```
AI Agent: "Let me analyze resource usage and suggest optimizations."
```

**AI Actions:**
1. Call `promql_instant` → Get resource metrics
2. Call `get_pods` → Check pod specifications
3. **Analyze patterns** and **suggest changes**

#### Implementation:
```python
async def cost_optimization_workflow():
    # 1. Get resource usage
    cpu_usage = await call_tool("promql_instant", {
        "query": "rate(container_cpu_usage_seconds_total[1h])"
    })
    
    memory_usage = await call_tool("promql_instant", {
        "query": "container_memory_usage_bytes"
    })
    
    # 2. Get pod specs
    pods = await call_tool("get_pods", {"namespace": "default"})
    
    # 3. Analyze and suggest optimizations
    optimizations = analyze_resource_usage(cpu_usage, memory_usage, pods)
    return optimizations
```

---

## Why MCP vs Traditional Scripts

### Scripts vs MCP - The Key Differences

| **Aspect** | **Scripts** | **MCP Server** |
|------------|-------------|----------------|
| **AI Integration** | ❌ AI can't execute scripts | ✅ AI can call tools directly |
| **Security** | ❌ Full system access | ✅ Controlled, granular access |
| **Error Handling** | ❌ Manual, inconsistent | ✅ Standardized, structured |
| **Reusability** | ❌ One-off, hardcoded | ✅ Reusable across AI systems |
| **Validation** | ❌ Manual input checking | ✅ Automatic schema validation |
| **Audit Trail** | ❌ Basic logging | ✅ Comprehensive metrics & logs |
| **Rate Limiting** | ❌ Manual implementation | ✅ Built-in protection |
| **Documentation** | ❌ Manual, often outdated | ✅ Auto-generated from schemas |

### Example: Why Scripts Don't Work for AI

#### Traditional Script Approach:
```bash
#!/bin/bash
kubectl get pods -n default
kubectl logs nginx-pod
prometheus-query "up"
```

**Problems:**
- AI can't execute bash scripts
- No error handling
- No input validation
- No security controls
- No structured output

#### MCP Approach:
```json
{
  "tool": "get_pods",
  "arguments": {"namespace": "default"},
  "result": {
    "pods": [...],
    "total_count": 3,
    "execution_time": 0.049
  }
}
```

**Benefits:**
- AI can call tools directly
- Structured error handling
- Automatic input validation
- Built-in security controls
- Consistent output format

---

## AI Agent Integration Flow

### Complete Flow Example

#### Step 1: AI Agent Needs Information
```
AI Agent: "I need to check if the nginx pods are healthy and get their resource usage"
```

#### Step 2: AI Discovers Available Tools
```bash
curl http://localhost:8000/mcp/tools
```

**Response:**
```json
{
  "tools": [
    {
      "name": "get_pods",
      "description": "List pods in a namespace",
      "input_schema": {
        "type": "object",
        "properties": {
          "namespace": {"type": "string"},
          "limit": {"type": "integer"}
        }
      }
    },
    {
      "name": "promql_instant", 
      "description": "Execute PromQL instant query",
      "input_schema": {
        "type": "object",
        "properties": {
          "query": {"type": "string"},
          "time": {"type": "string"}
        }
      }
    }
  ]
}
```

#### Step 3: AI Agent Calls Tools
```bash
# First, get pod status
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_pods", "arguments": {"namespace": "default"}}'

# Then, get resource metrics
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "promql_instant", "arguments": {"query": "kube_pod_container_resource_requests{namespace=\"default\"}"}}'
```

#### Step 4: AI Agent Processes Results
The AI receives **structured, validated data** and can:
- Analyze pod health
- Check resource usage
- Identify issues
- Make recommendations
- Take actions

### AI Agent Experience Comparison

#### Without MCP:
```
AI: "I need to check pod health"
Human: "Run kubectl get pods"
AI: "I can't run commands"
Human: "I'll do it for you..."
```

#### With MCP:
```
AI: "I need to check pod health"
AI: *calls get_pods tool*
AI: "I see 3 nginx pods, all healthy. 
     CPU usage is normal. 
     I recommend checking the logs for any warnings."
```

---

## Security and Best Practices

### 1. RBAC (Role-Based Access Control)

#### Namespace Restrictions
```python
def is_namespace_allowed(namespace: str) -> bool:
    """Check if namespace is allowed for the current user."""
    return namespace in settings.allowed_namespaces
```

#### Resource Access Controls
```python
def is_tool_allowed(tool_name: str) -> bool:
    """Check if tool is allowed for the current user."""
    return tool_name in settings.allowed_tools
```

### 2. Input Validation

#### Schema Validation
```python
class PodsRequest(BaseModel):
    namespace: str = Field(..., description="Kubernetes namespace")
    limit: int = Field(100, ge=1, le=1000, description="Maximum number of pods")
    label_selector: Optional[str] = Field(None, description="Label selector filter")
```

#### Type Safety
```python
def validate_pod_name(pod_name: str) -> str:
    """Validate pod name format."""
    if not re.match(r'^[a-z0-9]([-a-z0-9]*[a-z0-9])?$', pod_name):
        raise ValueError("Invalid pod name format")
    return pod_name
```

### 3. Audit Logging

#### Request Logging
```python
logger.info(f"Tool call: {tool_call.tool} with args: {tool_call.arguments}")
```

#### Metrics Collection
```python
TOOL_CALL_COUNT.labels(tool_name=tool_call.tool, status="success").inc()
```

### 4. Error Handling

#### Structured Error Responses
```python
class MCPToolResult(BaseModel):
    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    execution_time: float
    timestamp: str
```

#### Graceful Degradation
```python
try:
    result = await handler(tool_call.arguments)
except Exception as e:
    logger.error(f"Error during tool call: {e}", exc_info=True)
    raise HTTPException(status_code=500, detail=str(e))
```

---

## Learning Outcomes

### Technical Skills Gained

#### 1. MCP Protocol
- **Understanding**: Deep knowledge of Model Context Protocol
- **Implementation**: Building real MCP servers
- **Standards**: Following industry best practices

#### 2. Kubernetes Integration
- **API Knowledge**: Deep understanding of K8s API
- **Client Libraries**: Using official Python client
- **RBAC**: Implementing proper access controls

#### 3. Prometheus Integration
- **Query Language**: PromQL proficiency
- **Metrics**: Understanding time-series data
- **Monitoring**: Real-time system observation

#### 4. FastAPI Development
- **Modern Python**: Async/await patterns
- **API Design**: RESTful API best practices
- **Documentation**: Auto-generated OpenAPI docs

#### 5. Security Implementation
- **RBAC**: Role-based access control
- **Input Validation**: Schema-based validation
- **Audit Trails**: Comprehensive logging

### Architecture Skills

#### 1. System Design
- **Microservices**: Modular, maintainable architecture
- **API Gateway**: Centralized tool management
- **Security**: Defense in depth

#### 2. Error Handling
- **Structured Errors**: Consistent error responses
- **Graceful Degradation**: System resilience
- **Monitoring**: Proactive issue detection

#### 3. Testing
- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end validation
- **Mock Testing**: Isolated testing

---

## Future Roadmap

### Immediate Enhancements

#### 1. Additional Tools
```python
# New MCP tools to implement
- get_services
- get_ingresses
- get_configmaps
- get_secrets
- get_persistent_volumes
- get_storage_classes
```

#### 2. Advanced Prometheus Queries
```python
# Complex monitoring queries
- Resource utilization trends
- Performance bottlenecks
- Capacity planning metrics
- Cost optimization data
```

#### 3. Grafana Integration
```python
# Enhanced dashboard features
- Custom dashboard creation
- Alert rule management
- User management
- Dashboard sharing
```

### Advanced Features

#### 1. AI Agent Actions
```python
# AI agents that can take actions
- Automatic scaling
- Pod restart
- Configuration updates
- Resource optimization
```

#### 2. Machine Learning Integration
```python
# ML-powered insights
- Anomaly detection
- Predictive scaling
- Performance optimization
- Cost prediction
```

#### 3. Multi-Cluster Support
```python
# Support for multiple clusters
- Cluster discovery
- Cross-cluster queries
- Unified monitoring
- Centralized management
```

### Production Deployment

#### 1. Container Orchestration
```yaml
# Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp-server
spec:
  replicas: 3
  selector:
    matchLabels:
      app: mcp-server
  template:
    metadata:
      labels:
        app: mcp-server
    spec:
      containers:
      - name: mcp-server
        image: mcp-server:latest
        ports:
        - containerPort: 8000
```

#### 2. Monitoring and Observability
```yaml
# Prometheus monitoring
- Custom metrics
- Health checks
- Performance monitoring
- Alert rules
```

#### 3. Security Hardening
```yaml
# Security enhancements
- Network policies
- Pod security standards
- Secret management
- Certificate management
```

---

## Troubleshooting Guide

### Common Issues

#### 1. Kubernetes Connection Issues
```bash
# Check kubeconfig
kubectl config current-context

# Test connection
kubectl get pods

# Check permissions
kubectl auth can-i get pods
```

#### 2. Prometheus Connection Issues
```bash
# Check Prometheus status
curl http://localhost:9090/api/v1/query?query=up

# Test specific query
curl -X POST http://localhost:8000/mcp/tools/call \
  -d '{"tool": "promql_instant", "arguments": {"query": "up"}}'
```

#### 3. MCP Server Issues
```bash
# Check server logs
docker logs mcp-server

# Test health endpoint
curl http://localhost:8000/health

# Check tool catalog
curl http://localhost:8000/mcp/tools
```

### Debugging Commands

#### 1. Kubernetes Debugging
```bash
# Get pod details
kubectl describe pod <pod-name>

# Check events
kubectl get events --sort-by=.metadata.creationTimestamp

# View logs
kubectl logs <pod-name> --previous
```

#### 2. Prometheus Debugging
```bash
# Check targets
curl http://localhost:9090/api/v1/targets

# Test query
curl "http://localhost:9090/api/v1/query?query=up"

# Check configuration
curl http://localhost:9090/api/v1/status/config
```

#### 3. MCP Server Debugging
```bash
# Check server status
curl http://localhost:8000/health

# Test tool call
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_pods", "arguments": {"namespace": "default"}}'

# Check metrics
curl http://localhost:8000/metrics
```

---

## API Reference

### MCP Server Endpoints

#### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-05T15:27:55.679007",
  "version": "1.0.0"
}
```

#### 2. Tool Catalog
```http
GET /mcp/tools
```

**Response:**
```json
{
  "tools": [
    {
      "name": "get_pods",
      "description": "List pods in a namespace",
      "input_schema": {...}
    }
  ]
}
```

#### 3. Tool Execution
```http
POST /mcp/tools/call
```

**Request:**
```json
{
  "tool": "get_pods",
  "arguments": {
    "namespace": "default",
    "limit": 100
  }
}
```

**Response:**
```json
{
  "success": true,
  "result": {
    "namespace": "default",
    "pods": [...],
    "total_count": 3
  },
  "error": null,
  "execution_time": 0.049,
  "timestamp": "2025-09-05T15:27:55.679007"
}
```

### Available Tools

#### 1. Kubernetes Tools

##### get_pods
List pods in a namespace.

**Parameters:**
- `namespace` (string): Kubernetes namespace
- `limit` (integer): Maximum number of pods to return
- `label_selector` (string, optional): Label selector filter
- `field_selector` (string, optional): Field selector filter

**Example:**
```json
{
  "tool": "get_pods",
  "arguments": {
    "namespace": "default",
    "limit": 10
  }
}
```

##### get_pod_logs
Get logs from a specific pod.

**Parameters:**
- `pod_name` (string): Name of the pod
- `namespace` (string): Kubernetes namespace
- `lines` (integer): Number of log lines to return
- `container` (string, optional): Specific container name

**Example:**
```json
{
  "tool": "get_pod_logs",
  "arguments": {
    "pod_name": "nginx-deployment-744978647c-hnvjp",
    "namespace": "default",
    "lines": 50
  }
}
```

##### describe_deployment
Get detailed information about a deployment.

**Parameters:**
- `name` (string): Name of the deployment
- `namespace` (string): Kubernetes namespace

**Example:**
```json
{
  "tool": "describe_deployment",
  "arguments": {
    "name": "nginx-deployment",
    "namespace": "default"
  }
}
```

##### get_events
List events in a namespace.

**Parameters:**
- `namespace` (string, optional): Kubernetes namespace
- `limit` (integer): Maximum number of events to return
- `name` (string, optional): Filter by involved object name

**Example:**
```json
{
  "tool": "get_events",
  "arguments": {
    "namespace": "default",
    "limit": 50
  }
}
```

#### 2. Prometheus Tools

##### promql_instant
Execute a PromQL instant query.

**Parameters:**
- `query` (string): PromQL query string
- `time` (string, optional): Query time in ISO format

**Example:**
```json
{
  "tool": "promql_instant",
  "arguments": {
    "query": "up"
  }
}
```

##### promql_range
Execute a PromQL range query.

**Parameters:**
- `query` (string): PromQL query string
- `start` (string): Start time in ISO format
- `end` (string): End time in ISO format
- `step` (string): Query step size

**Example:**
```json
{
  "tool": "promql_range",
  "arguments": {
    "query": "rate(container_cpu_usage_seconds_total[5m])",
    "start": "2025-09-05T15:00:00Z",
    "end": "2025-09-05T15:30:00Z",
    "step": "1m"
  }
}
```

#### 3. Grafana Tools

##### grafana_link
Generate a Grafana dashboard link.

**Parameters:**
- `dashboard_name` (string): Name of the dashboard
- `time_range` (string, optional): Time range for the dashboard
- `variables` (object, optional): Dashboard variables

**Example:**
```json
{
  "tool": "grafana_link",
  "arguments": {
    "dashboard_name": "Kubernetes Pod Monitoring",
    "time_range": "1h"
  }
}
```

#### 4. Diagnostic Tools

##### why_slow
Diagnose performance issues.

**Parameters:**
- `namespace` (string): Kubernetes namespace
- `resource_type` (string): Type of resource to analyze

**Example:**
```json
{
  "tool": "why_slow",
  "arguments": {
    "namespace": "default",
    "resource_type": "pods"
  }
}
```

---

## Conclusion

This MCP server implementation represents a **production-ready solution** for AI-infrastructure integration. By following industry standards and best practices, we've created a system that:

1. **Enables AI agents** to safely interact with Kubernetes, Prometheus, and Grafana
2. **Provides security** through RBAC, input validation, and audit trails
3. **Offers standardization** through the MCP protocol
4. **Ensures reliability** through comprehensive error handling and monitoring
5. **Supports learning** through well-documented, maintainable code

The project demonstrates the **future of AI-infrastructure integration** and provides a solid foundation for building more advanced AI-powered DevOps tools.

### Key Takeaways

- **MCP is revolutionary** - It standardizes AI-system integration
- **Security is paramount** - Built-in controls prevent unauthorized access
- **Real data matters** - The server works with actual cluster data
- **Learning is valuable** - The implementation teaches modern DevOps practices
- **Future is bright** - This is just the beginning of AI-powered infrastructure

**Your MCP server is not just a learning project - it's a real, production-ready tool that represents the future of AI-infrastructure integration!** 🚀
