# K8s + Prometheus + Grafana MCP Server

A Model Context Protocol (MCP) server that provides safe, read-first tools for Kubernetes diagnostics and Prometheus queries, returning Grafana dashboard links for fast operator context.

## 🎯 Learning Objectives

This project teaches:
- **MCP Protocol Implementation** - Building standardized AI agent tools
- **Kubernetes API Integration** - Safe, RBAC-controlled cluster introspection
- **Prometheus Query Language** - PromQL integration and validation
- **Grafana Dashboard Integration** - Dynamic dashboard linking
- **Async Python Development** - FastAPI, httpx, and concurrent operations
- **Container Orchestration** - Kind cluster setup and deployment

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   MCP Client    │───▶│   MCP Server     │───▶│   Kubernetes    │
│   (Claude)      │    │   (FastAPI)      │    │   API Server    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   Prometheus     │
                       │   HTTP API       │
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   Grafana        │
                       │   Dashboards     │
                       └──────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Kind (Kubernetes in Docker)
- Kubectl

### Local Development
```bash
# 1. Set up Python environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Start local services
docker-compose up -d

# 3. Set up Kind cluster with monitoring
make setup-kind

# 4. Run the MCP server
make dev
```

### Testing MCP Tools
```bash
# Test with curl
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_pods", "arguments": {"namespace": "default"}}'
```

## 📚 Learning Path

1. **Week 1**: MCP Foundation & FastAPI Setup
2. **Week 2**: Kubernetes API Integration
3. **Week 3**: Prometheus Query Integration
4. **Week 4**: Grafana Dashboard Linking
5. **Week 5**: Advanced Tools & Testing

## 🛠️ Tech Stack

- **Backend**: Python 3.11, FastAPI, Uvicorn
- **Kubernetes**: kubernetes-python-client
- **Metrics**: httpx, prometheus-client
- **Validation**: Pydantic
- **Testing**: pytest, pytest-asyncio
- **Container**: Docker, Kind
- **Monitoring**: kube-prometheus-stack

## 📖 Documentation

- [Architecture](docs/architecture.md) - System design and data flow
- [API Reference](docs/api.md) - MCP tools and schemas
- [Development Guide](docs/development.md) - Local setup and testing
- [Deployment](docs/deployment.md) - Production deployment

## 🤝 Contributing

This is a learning project! Feel free to:
- Ask questions
- Suggest improvements
- Add new MCP tools
- Improve documentation
