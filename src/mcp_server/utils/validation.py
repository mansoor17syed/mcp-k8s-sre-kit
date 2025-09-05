"""
Validation utilities for the K8s MCP Server.

This module provides validation functions for Kubernetes resource names,
namespaces, and other common validation tasks.
"""

import re
from typing import Optional


def validate_namespace(namespace: str) -> bool:
    """
    Validate Kubernetes namespace format.
    
    Args:
        namespace: Namespace name to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not namespace:
        return False
    
    # Check length
    if len(namespace) > 63:
        return False
    
    # Check format: alphanumeric characters and hyphens
    if not re.match(r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?$', namespace):
        return False
    
    return True


def validate_resource_name(name: str) -> bool:
    """
    Validate Kubernetes resource name format.
    
    Args:
        name: Resource name to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not name:
        return False
    
    # Check length
    if len(name) > 253:
        return False
    
    # Check format: alphanumeric characters, hyphens, and dots
    if not re.match(r'^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$', name):
        return False
    
    return True


def validate_label_selector(selector: str) -> bool:
    """
    Validate Kubernetes label selector format.
    
    Args:
        selector: Label selector to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not selector:
        return True  # Empty selector is valid
    
    # Basic validation for common selector patterns
    # This is a simplified validation - in production, you'd want more comprehensive checks
    try:
        # Check for basic key=value patterns
        parts = selector.split(',')
        for part in parts:
            part = part.strip()
            if '=' in part:
                key, value = part.split('=', 1)
                if not key.strip() or not value.strip():
                    return False
            elif part in ['!', 'in', 'notin', 'exists', 'doesnotexist']:
                # These are valid operators
                continue
            else:
                # Must be a valid key
                if not re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9-_.]*[a-zA-Z0-9])?$', part):
                    return False
    except Exception:
        return False
    
    return True


def validate_field_selector(selector: str) -> bool:
    """
    Validate Kubernetes field selector format.
    
    Args:
        selector: Field selector to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not selector:
        return True  # Empty selector is valid
    
    # Basic validation for field selectors
    try:
        parts = selector.split(',')
        for part in parts:
            part = part.strip()
            if '=' in part:
                key, value = part.split('=', 1)
                if not key.strip() or not value.strip():
                    return False
            else:
                return False
    except Exception:
        return False
    
    return True


def validate_promql_query(query: str) -> bool:
    """
    Validate PromQL query format.
    
    Args:
        query: PromQL query to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not query or not query.strip():
        return False
    
    # Basic security checks
    dangerous_functions = ['eval', 'exec', 'system']
    query_lower = query.lower()
    
    for func in dangerous_functions:
        if func in query_lower:
            return False
    
    # Check for reasonable length
    if len(query) > 1000:
        return False
    
    return True


def validate_time_range(start_time: str, end_time: str) -> bool:
    """
    Validate time range format.
    
    Args:
        start_time: Start time string
        end_time: End time string
        
    Returns:
        True if valid, False otherwise
    """
    try:
        from datetime import datetime
        
        # Try to parse as ISO format
        start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        
        # Check that end is after start
        if end_dt <= start_dt:
            return False
        
        # Check maximum range (1 hour)
        max_range_hours = 1
        if (end_dt - start_dt).total_seconds() > max_range_hours * 3600:
            return False
        
        return True
    except Exception:
        return False


def validate_step_size(step: str) -> bool:
    """
    Validate Prometheus step size format.
    
    Args:
        step: Step size string (e.g., "15s", "1m", "5m")
        
    Returns:
        True if valid, False otherwise
    """
    if not step:
        return False
    
    # Check format: number followed by unit
    pattern = r'^\d+[smhd]$'
    return bool(re.match(pattern, step))


def sanitize_log_content(content: str, max_length: int = 10000) -> str:
    """
    Sanitize log content for safe display.
    
    Args:
        content: Log content to sanitize
        max_length: Maximum length to keep
        
    Returns:
        Sanitized log content
    """
    if not content:
        return ""
    
    # Truncate if too long
    if len(content) > max_length:
        content = content[:max_length] + "... [truncated]"
    
    # Remove or replace potentially sensitive information
    # This is a basic implementation - in production, you'd want more comprehensive sanitization
    sensitive_patterns = [
        (r'password["\s]*[:=]["\s]*[^\s,}]+', 'password="***"'),
        (r'token["\s]*[:=]["\s]*[^\s,}]+', 'token="***"'),
        (r'key["\s]*[:=]["\s]*[^\s,}]+', 'key="***"'),
        (r'secret["\s]*[:=]["\s]*[^\s,}]+', 'secret="***"'),
    ]
    
    for pattern, replacement in sensitive_patterns:
        content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
    
    return content


def validate_grafana_url(url: str) -> bool:
    """
    Validate Grafana URL format.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not url:
        return False
    
    # Check URL format
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def validate_dashboard_uid(uid: str) -> bool:
    """
    Validate Grafana dashboard UID format.
    
    Args:
        uid: Dashboard UID to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not uid:
        return False
    
    # Check length
    if len(uid) > 40:
        return False
    
    # Check format: alphanumeric characters, hyphens, and underscores
    if not re.match(r'^[a-zA-Z0-9_-]+$', uid):
        return False
    
    return True


class ValidationError(Exception):
    """Custom validation error."""
    
    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(message)
