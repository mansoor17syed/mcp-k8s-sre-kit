"""
Logging configuration for the K8s MCP Server.

This module provides structured logging setup with JSON formatting,
log levels, and proper error handling.
"""

import logging
import logging.config
import sys
from typing import Optional

import structlog
from pythonjsonlogger import jsonlogger


def setup_logging(log_level: str = "INFO", log_format: str = "json") -> None:
    """
    Setup structured logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Log format (json, text)
    """
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer() if log_format == "json" else structlog.dev.ConsoleRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format="%(message)s",
        stream=sys.stdout,
    )
    
    # Configure specific loggers
    loggers = {
        "uvicorn": "INFO",
        "uvicorn.access": "INFO",
        "uvicorn.error": "INFO",
        "fastapi": "INFO",
        "httpx": "WARNING",
        "kubernetes": "WARNING",
    }
    
    for logger_name, level in loggers.items():
        logging.getLogger(logger_name).setLevel(getattr(logging, level.upper()))
    
    # Get logger
    logger = structlog.get_logger()
    logger.info("Logging configured", level=log_level, format=log_format)


def get_logger(name: Optional[str] = None) -> structlog.BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (defaults to calling module)
        
    Returns:
        Structured logger instance
    """
    return structlog.get_logger(name)


class RequestLogger:
    """Request logging helper."""
    
    def __init__(self, logger: structlog.BoundLogger):
        self.logger = logger
    
    def log_request(self, method: str, path: str, **kwargs):
        """Log incoming request."""
        self.logger.info(
            "Request received",
            method=method,
            path=path,
            **kwargs
        )
    
    def log_response(self, status_code: int, duration: float, **kwargs):
        """Log response."""
        self.logger.info(
            "Response sent",
            status_code=status_code,
            duration=duration,
            **kwargs
        )
    
    def log_error(self, error: Exception, **kwargs):
        """Log error."""
        self.logger.error(
            "Error occurred",
            error=str(error),
            error_type=type(error).__name__,
            **kwargs
        )


class ToolLogger:
    """Tool execution logging helper."""
    
    def __init__(self, logger: structlog.BoundLogger):
        self.logger = logger
    
    def log_tool_call(self, tool_name: str, arguments: dict, **kwargs):
        """Log tool call."""
        self.logger.info(
            "Tool called",
            tool_name=tool_name,
            arguments=arguments,
            **kwargs
        )
    
    def log_tool_result(self, tool_name: str, success: bool, duration: float, **kwargs):
        """Log tool result."""
        self.logger.info(
            "Tool completed",
            tool_name=tool_name,
            success=success,
            duration=duration,
            **kwargs
        )
    
    def log_tool_error(self, tool_name: str, error: Exception, **kwargs):
        """Log tool error."""
        self.logger.error(
            "Tool error",
            tool_name=tool_name,
            error=str(error),
            error_type=type(error).__name__,
            **kwargs
        )
