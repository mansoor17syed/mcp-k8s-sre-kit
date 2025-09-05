"""
K8s MCP Server - Model Context Protocol server for Kubernetes, Prometheus, and Grafana integration.

This package provides a comprehensive MCP server that enables AI agents to safely
interact with Kubernetes clusters, query Prometheus metrics, and generate Grafana
dashboard links for rapid incident response and cluster diagnostics.
"""

__version__ = "0.1.0"
__author__ = "Mansoora"
__email__ = "mansoora@example.com"

from .main import app

__all__ = ["app"]
