"""
Main FastAPI application for the K8s MCP Server.

This module provides the core FastAPI application with MCP protocol endpoints,
tool registration, and request handling.
"""

import logging
import time
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from .config import get_settings, is_tool_allowed
from .schemas.mcp import (
    MCPTool,
    MCPToolCall,
    MCPToolResult,
    MCPToolCatalog,
    MCPHealthCheck,
    MCPError,
    MCPBatchRequest,
    MCPBatchResponse,
)
from .utils.logging import setup_logging
from .utils.metrics import setup_metrics

# Initialize settings
settings = get_settings()

# Setup logging
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)

# Setup metrics
setup_metrics()

# Prometheus metrics
REQUEST_COUNT = Counter(
    'mcp_requests_total',
    'Total number of MCP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'mcp_request_duration_seconds',
    'MCP request duration in seconds',
    ['method', 'endpoint']
)

TOOL_CALL_COUNT = Counter(
    'mcp_tool_calls_total',
    'Total number of tool calls',
    ['tool_name', 'status']
)

# Create FastAPI app
app = FastAPI(
    title="K8s MCP Server",
    description="Model Context Protocol server for Kubernetes, Prometheus, and Grafana integration",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tool registry
TOOL_REGISTRY: Dict[str, MCPTool] = {}

# Server start time for uptime calculation
SERVER_START_TIME = time.time()


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Middleware for collecting metrics."""
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Update metrics
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    REQUEST_DURATION.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Middleware for request logging."""
    start_time = time.time()
    
    logger.info(
        f"Request: {request.method} {request.url.path}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "query_params": dict(request.query_params),
            "client_ip": request.client.host if request.client else None,
        }
    )
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    logger.info(
        f"Response: {response.status_code} in {duration:.3f}s",
        extra={
            "status_code": response.status_code,
            "duration": duration,
        }
    )
    
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "details": {"exception": str(exc)},
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with basic information."""
    return {
        "name": "K8s MCP Server",
        "version": "0.1.0",
        "description": "Model Context Protocol server for Kubernetes, Prometheus, and Grafana",
        "docs": "/docs",
        "health": "/health",
        "tools": "/mcp/tools",
    }


@app.get("/health", response_model=MCPHealthCheck)
async def health_check():
    """Health check endpoint."""
    # Check dependencies
    dependencies = {
        "kubernetes": "unknown",
        "prometheus": "unknown",
        "grafana": "unknown",
    }
    
    # TODO: Implement actual dependency checks
    # For now, assume all dependencies are healthy
    dependencies.update({
        "kubernetes": "healthy",
        "prometheus": "healthy", 
        "grafana": "healthy",
    })
    
    return MCPHealthCheck(
        status="healthy",
        version="0.1.0",
        uptime=time.time() - SERVER_START_TIME,
        tools_count=len(TOOL_REGISTRY),
        dependencies=dependencies,
    )


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/mcp/tools", response_model=MCPToolCatalog)
async def get_tools():
    """Get available MCP tools."""
    return MCPToolCatalog(
        tools=list(TOOL_REGISTRY.values()),
        server_name="K8s MCP Server",
        server_version="0.1.0",
        protocol_version="1.0.0",
        capabilities={
            "tools": True,
            "resources": False,
            "prompts": False,
            "logging": True,
        },
    )


@app.post("/mcp/tools/call", response_model=MCPToolResult)
async def call_tool(tool_call: MCPToolCall):
    """Call an MCP tool."""
    start_time = time.time()
    
    # Validate tool exists
    if tool_call.tool not in TOOL_REGISTRY:
        TOOL_CALL_COUNT.labels(tool_name=tool_call.tool, status="not_found").inc()
        raise HTTPException(
            status_code=404,
            detail=f"Tool '{tool_call.tool}' not found"
        )
    
    # Check if tool is allowed
    if not is_tool_allowed(tool_call.tool):
        TOOL_CALL_COUNT.labels(tool_name=tool_call.tool, status="forbidden").inc()
        raise HTTPException(
            status_code=403,
            detail=f"Tool '{tool_call.tool}' is not allowed"
        )
    
    try:
        # Import and call actual tool handlers
        from .tools.k8s_tools import (
            get_pods_handler, get_pod_logs_handler, 
            describe_deployment_handler, get_events_handler
        )
        from .tools.prometheus_tools import (
            promql_instant_handler, promql_range_handler
        )
        from .tools.grafana_tools import grafana_link_handler
        from .tools.diagnostic_tools import why_slow_handler
        
        # Map tool names to handlers
        tool_handlers = {
            "get_pods": get_pods_handler,
            "get_pod_logs": get_pod_logs_handler,
            "describe_deployment": describe_deployment_handler,
            "get_events": get_events_handler,
            "promql_instant": promql_instant_handler,
            "promql_range": promql_range_handler,
            "grafana_link": grafana_link_handler,
            "why_slow": why_slow_handler,
        }
        
        # Call the actual tool handler
        handler = tool_handlers.get(tool_call.tool)
        if handler:
            result = await handler(tool_call.arguments)
        else:
            result = {
                "message": f"Tool '{tool_call.tool}' handler not implemented",
                "arguments": tool_call.arguments,
                "timestamp": datetime.utcnow().isoformat(),
            }
        
        execution_time = time.time() - start_time
        TOOL_CALL_COUNT.labels(tool_name=tool_call.tool, status="success").inc()
        
        return MCPToolResult(
            success=True,
            result=result,
            execution_time=execution_time,
            request_id=tool_call.request_id,
        )
        
    except Exception as e:
        execution_time = time.time() - start_time
        TOOL_CALL_COUNT.labels(tool_name=tool_call.tool, status="error").inc()
        
        logger.error(f"Tool execution error: {e}", exc_info=True)
        
        return MCPToolResult(
            success=False,
            result=None,
            error=str(e),
            error_code="EXECUTION_ERROR",
            execution_time=execution_time,
            request_id=tool_call.request_id,
        )


@app.post("/mcp/tools/batch", response_model=MCPBatchResponse)
async def call_tools_batch(batch_request: MCPBatchRequest):
    """Call multiple MCP tools in batch."""
    start_time = time.time()
    results = []
    successful_requests = 0
    failed_requests = 0
    
    # Process each tool call
    for tool_call in batch_request.requests:
        try:
            result = await call_tool(tool_call)
            results.append(result)
            
            if result.success:
                successful_requests += 1
            else:
                failed_requests += 1
                
        except Exception as e:
            failed_requests += 1
            results.append(MCPToolResult(
                success=False,
                result=None,
                error=str(e),
                error_code="BATCH_ERROR",
                execution_time=0.0,
                request_id=tool_call.request_id,
            ))
    
    execution_time = time.time() - start_time
    
    return MCPBatchResponse(
        results=results,
        total_requests=len(batch_request.requests),
        successful_requests=successful_requests,
        failed_requests=failed_requests,
        execution_time=execution_time,
        request_id=batch_request.request_id,
    )


def register_tool(tool: MCPTool):
    """Register an MCP tool."""
    TOOL_REGISTRY[tool.name] = tool
    logger.info(f"Registered tool: {tool.name}")


def register_default_tools():
    """Register default MCP tools."""
    from .tools import (
        get_pods_tool,
        get_pod_logs_tool,
        describe_deployment_tool,
        get_events_tool,
        promql_instant_tool,
        promql_range_tool,
        grafana_link_tool,
        why_slow_tool,
    )
    
    # Register all tools
    tools = [
        get_pods_tool,
        get_pod_logs_tool,
        describe_deployment_tool,
        get_events_tool,
        promql_instant_tool,
        promql_range_tool,
        grafana_link_tool,
        why_slow_tool,
    ]
    
    for tool in tools:
        register_tool(tool)


# Register default tools on startup
@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info("Starting K8s MCP Server...")
    register_default_tools()
    logger.info(f"Registered {len(TOOL_REGISTRY)} tools")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("Shutting down K8s MCP Server...")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
