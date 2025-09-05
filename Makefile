.PHONY: help dev test lint format clean setup-kind setup-prometheus

help: ## Show this help message
	@echo "K8s MCP Server - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Start development server with hot reload
	@echo "🚀 Starting MCP Server in development mode..."
	uvicorn src.mcp_server.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug

test: ## Run all tests
	@echo "🧪 Running tests..."
	pytest tests/ -v --cov=src/mcp_server --cov-report=html --cov-report=term

test-unit: ## Run unit tests only
	@echo "🧪 Running unit tests..."
	pytest tests/unit/ -v

test-integration: ## Run integration tests
	@echo "🧪 Running integration tests..."
	pytest tests/integration/ -v

lint: ## Run linting checks
	@echo "🔍 Running linting checks..."
	flake8 src/ tests/
	mypy src/
	black --check src/ tests/
	isort --check-only src/ tests/

format: ## Format code
	@echo "✨ Formatting code..."
	black src/ tests/
	isort src/ tests/

clean: ## Clean up generated files
	@echo "🧹 Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/ .mypy_cache/

setup-kind: ## Set up Kind cluster with monitoring stack
	@echo "🐳 Setting up Kind cluster..."
	@if ! kind get clusters | grep -q k8s-mcp; then \
		kind create cluster --name k8s-mcp --config scripts/kind-config.yaml; \
		kubectl cluster-info --context kind-k8s-mcp; \
	else \
		echo "Kind cluster 'k8s-mcp' already exists"; \
	fi

setup-prometheus: ## Install Prometheus and Grafana stack
	@echo "📊 Setting up monitoring stack..."
	@if ! kubectl get namespace monitoring >/dev/null 2>&1; then \
		kubectl create namespace monitoring; \
	fi
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
	helm repo update
	helm upgrade --install kube-prometheus prometheus-community/kube-prometheus-stack \
		--namespace monitoring \
		--set grafana.adminPassword=admin123 \
		--set prometheus.prometheusSpec.serviceMonitorSelectorNilUsesHelmValues=false \
		--wait
	@echo "✅ Monitoring stack installed!"
	@echo "Grafana: http://localhost:3000 (admin/admin123)"
	@echo "Prometheus: http://localhost:9090"

setup-sample-apps: ## Deploy sample applications for testing
	@echo "🚀 Deploying sample applications..."
	kubectl apply -f examples/sample-apps/
	@echo "✅ Sample apps deployed!"

port-forward: ## Set up port forwarding for services
	@echo "🔗 Setting up port forwarding..."
	@echo "Grafana: http://localhost:3000"
	@echo "Prometheus: http://localhost:9090"
	@echo "MCP Server: http://localhost:8000"
	@echo ""
	@echo "Run in separate terminals:"
	@echo "kubectl port-forward -n monitoring svc/kube-prometheus-grafana 3000:80"
	@echo "kubectl port-forward -n monitoring svc/kube-prometheus-prometheus 9090:9090"

install: ## Install the package in development mode
	@echo "📦 Installing package in development mode..."
	pip install -e .

install-dev: ## Install development dependencies
	@echo "📦 Installing development dependencies..."
	pip install -e ".[dev]"

docker-build: ## Build Docker image
	@echo "🐳 Building Docker image..."
	docker build -t k8s-mcp-server:latest .

docker-run: ## Run Docker container
	@echo "🐳 Running Docker container..."
	docker run -p 8000:8000 \
		-e KUBECONFIG=/tmp/kubeconfig \
		-e PROMETHEUS_URL=http://host.docker.internal:9090 \
		-e GRAFANA_URL=http://host.docker.internal:3000 \
		-v ~/.kube/config:/tmp/kubeconfig:ro \
		k8s-mcp-server:latest

logs: ## Show application logs
	@echo "📋 Showing logs..."
	kubectl logs -f deployment/mcp-server -n default

status: ## Show cluster and service status
	@echo "📊 Cluster Status:"
	@echo "=================="
	@echo "Kind clusters:"
	@kind get clusters
	@echo ""
	@echo "Kubernetes nodes:"
	@kubectl get nodes
	@echo ""
	@echo "Monitoring namespace:"
	@kubectl get pods -n monitoring
	@echo ""
	@echo "MCP Server:"
	@kubectl get pods -l app=mcp-server
