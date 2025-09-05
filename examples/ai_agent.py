#!/usr/bin/env python3
"""
Custom AI Agent that uses the MCP Server for Kubernetes management.
This agent can autonomously monitor, diagnose, and manage your cluster.
"""

import asyncio
import json
import httpx
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KubernetesAIAgent:
    """
    AI Agent that can autonomously manage Kubernetes infrastructure
    using the MCP server.
    """
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000"):
        self.mcp_server_url = mcp_server_url
        self.client = httpx.AsyncClient(timeout=30.0)
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call an MCP tool and return the result."""
        try:
            response = await self.client.post(
                f"{self.mcp_server_url}/mcp/tools/call",
                json={
                    "tool": tool_name,
                    "arguments": arguments
                }
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available MCP tools."""
        try:
            response = await self.client.get(f"{self.mcp_server_url}/mcp/tools")
            response.raise_for_status()
            return response.json().get("tools", [])
        except Exception as e:
            logger.error(f"Error getting tools: {e}")
            return []
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check of the cluster."""
        logger.info("🔍 Starting comprehensive health check...")
        
        health_report = {
            "timestamp": datetime.utcnow().isoformat(),
            "cluster_health": "unknown",
            "issues": [],
            "recommendations": [],
            "metrics": {}
        }
        
        # 1. Check pod health
        logger.info("📊 Checking pod health...")
        pods_result = await self.call_tool("get_pods", {"namespace": "default"})
        
        if pods_result.get("success"):
            pods = pods_result["result"]["pods"]
            unhealthy_pods = [p for p in pods if p["phase"] != "running"]
            
            if unhealthy_pods:
                health_report["issues"].append(f"Found {len(unhealthy_pods)} unhealthy pods")
                health_report["cluster_health"] = "degraded"
            else:
                logger.info(f"✅ All {len(pods)} pods are healthy")
        else:
            health_report["issues"].append("Failed to check pod health")
            health_report["cluster_health"] = "unknown"
        
        # 2. Check Prometheus metrics
        logger.info("📈 Checking cluster metrics...")
        metrics_result = await self.call_tool("promql_instant", {"query": "up"})
        
        if metrics_result.get("success"):
            up_metrics = metrics_result["result"]["result"]
            total_services = len(up_metrics)
            healthy_services = len([m for m in up_metrics if m["value"] == 1.0])
            
            health_report["metrics"]["total_services"] = total_services
            health_report["metrics"]["healthy_services"] = healthy_services
            health_report["metrics"]["health_percentage"] = (healthy_services / total_services) * 100
            
            if health_report["metrics"]["health_percentage"] < 90:
                health_report["issues"].append(f"Only {health_report['metrics']['health_percentage']:.1f}% of services are healthy")
                if health_report["cluster_health"] != "degraded":
                    health_report["cluster_health"] = "degraded"
            else:
                logger.info(f"✅ {health_report['metrics']['health_percentage']:.1f}% of services are healthy")
        
        # 3. Check recent events
        logger.info("📋 Checking recent events...")
        events_result = await self.call_tool("get_events", {"namespace": "default", "limit": 20})
        
        if events_result.get("success"):
            events = events_result["result"]["events"]
            error_events = [e for e in events if e["type"] in ["Warning", "Error"]]
            
            if error_events:
                health_report["issues"].extend([f"Recent {e['type']}: {e['message']}" for e in error_events[:5]])
                if health_report["cluster_health"] == "unknown":
                    health_report["cluster_health"] = "degraded"
            else:
                logger.info("✅ No recent error events found")
        
        # 4. Generate recommendations
        if health_report["cluster_health"] == "degraded":
            health_report["recommendations"].append("Investigate the issues listed above")
            health_report["recommendations"].append("Check pod logs for more details")
            health_report["recommendations"].append("Consider scaling resources if needed")
        elif health_report["cluster_health"] == "unknown":
            health_report["recommendations"].append("Unable to determine cluster health - check MCP server connectivity")
        else:
            health_report["cluster_health"] = "healthy"
            health_report["recommendations"].append("Cluster is healthy - continue monitoring")
        
        return health_report
    
    async def diagnose_performance_issues(self, namespace: str = "default") -> Dict[str, Any]:
        """Diagnose performance issues in the cluster."""
        logger.info(f"🔍 Diagnosing performance issues in namespace: {namespace}")
        
        diagnosis = {
            "timestamp": datetime.utcnow().isoformat(),
            "namespace": namespace,
            "issues": [],
            "recommendations": [],
            "metrics": {}
        }
        
        # 1. Check CPU usage
        cpu_result = await self.call_tool("promql_instant", {
            "query": f"rate(container_cpu_usage_seconds_total{{namespace=\"{namespace}\"}}[5m])"
        })
        
        if cpu_result.get("success"):
            cpu_metrics = cpu_result["result"]["result"]
            high_cpu_pods = [m for m in cpu_metrics if float(m["value"]) > 0.8]
            
            if high_cpu_pods:
                diagnosis["issues"].append(f"Found {len(high_cpu_pods)} pods with high CPU usage (>80%)")
                diagnosis["recommendations"].append("Consider scaling up CPU resources or optimizing application code")
            
            diagnosis["metrics"]["cpu_usage"] = {
                "total_pods": len(cpu_metrics),
                "high_cpu_pods": len(high_cpu_pods)
            }
        
        # 2. Check memory usage
        memory_result = await self.call_tool("promql_instant", {
            "query": f"container_memory_usage_bytes{{namespace=\"{namespace}\"}}"
        })
        
        if memory_result.get("success"):
            memory_metrics = memory_result["result"]["result"]
            # Convert bytes to MB for easier reading
            high_memory_pods = []
            for metric in memory_metrics:
                memory_mb = float(metric["value"]) / (1024 * 1024)
                if memory_mb > 1000:  # More than 1GB
                    high_memory_pods.append({
                        "pod": metric["metric"].get("pod", "unknown"),
                        "memory_mb": memory_mb
                    })
            
            if high_memory_pods:
                diagnosis["issues"].append(f"Found {len(high_memory_pods)} pods with high memory usage (>1GB)")
                diagnosis["recommendations"].append("Consider increasing memory limits or optimizing memory usage")
            
            diagnosis["metrics"]["memory_usage"] = {
                "total_pods": len(memory_metrics),
                "high_memory_pods": len(high_memory_pods)
            }
        
        # 3. Check pod restart counts
        pods_result = await self.call_tool("get_pods", {"namespace": namespace})
        
        if pods_result.get("success"):
            pods = pods_result["result"]["pods"]
            restarting_pods = [p for p in pods if p["restart_count"] > 0]
            
            if restarting_pods:
                diagnosis["issues"].append(f"Found {len(restarting_pods)} pods that have restarted")
                diagnosis["recommendations"].append("Check pod logs to identify restart causes")
            
            diagnosis["metrics"]["pod_restarts"] = {
                "total_pods": len(pods),
                "restarting_pods": len(restarting_pods)
            }
        
        return diagnosis
    
    async def auto_scale_recommendation(self, namespace: str = "default") -> Dict[str, Any]:
        """Analyze resource usage and provide scaling recommendations."""
        logger.info(f"📊 Analyzing scaling needs for namespace: {namespace}")
        
        scaling_analysis = {
            "timestamp": datetime.utcnow().isoformat(),
            "namespace": namespace,
            "recommendations": [],
            "current_state": {},
            "projected_needs": {}
        }
        
        # 1. Get current pod count
        pods_result = await self.call_tool("get_pods", {"namespace": namespace})
        
        if pods_result.get("success"):
            pods = pods_result["result"]["pods"]
            scaling_analysis["current_state"]["pod_count"] = len(pods)
            
            # 2. Analyze CPU usage trends
            cpu_result = await self.call_tool("promql_instant", {
                "query": f"rate(container_cpu_usage_seconds_total{{namespace=\"{namespace}\"}}[5m])"
            })
            
            if cpu_result.get("success"):
                cpu_metrics = cpu_result["result"]["result"]
                avg_cpu = sum(float(m["value"]) for m in cpu_metrics) / len(cpu_metrics) if cpu_metrics else 0
                
                scaling_analysis["current_state"]["avg_cpu_usage"] = avg_cpu
                
                if avg_cpu > 0.7:
                    scaling_analysis["recommendations"].append("High CPU usage detected - consider scaling up")
                    scaling_analysis["projected_needs"]["cpu_scaling"] = "scale_up"
                elif avg_cpu < 0.3:
                    scaling_analysis["recommendations"].append("Low CPU usage detected - consider scaling down")
                    scaling_analysis["projected_needs"]["cpu_scaling"] = "scale_down"
                else:
                    scaling_analysis["recommendations"].append("CPU usage is optimal - no scaling needed")
                    scaling_analysis["projected_needs"]["cpu_scaling"] = "maintain"
        
        return scaling_analysis
    
    async def generate_dashboard_links(self, namespace: str = "default") -> Dict[str, Any]:
        """Generate relevant Grafana dashboard links for monitoring."""
        logger.info(f"📊 Generating dashboard links for namespace: {namespace}")
        
        dashboard_links = {
            "timestamp": datetime.utcnow().isoformat(),
            "namespace": namespace,
            "dashboards": []
        }
        
        # Generate different dashboard links
        dashboards = [
            {
                "name": "Kubernetes Pod Overview",
                "description": "Overview of all pods in the namespace",
                "time_range": "1h"
            },
            {
                "name": "Resource Usage",
                "description": "CPU and memory usage metrics",
                "time_range": "6h"
            },
            {
                "name": "Pod Health",
                "description": "Pod status and restart information",
                "time_range": "24h"
            }
        ]
        
        for dashboard in dashboards:
            link_result = await self.call_tool("grafana_link", {
                "dashboard_name": dashboard["name"],
                "time_range": dashboard["time_range"],
                "variables": {"namespace": namespace}
            })
            
            if link_result.get("success"):
                dashboard_links["dashboards"].append({
                    "name": dashboard["name"],
                    "description": dashboard["description"],
                    "url": link_result["result"]["url"],
                    "time_range": dashboard["time_range"]
                })
        
        return dashboard_links

async def main():
    """Main function to demonstrate the AI agent capabilities."""
    print("🤖 Starting Kubernetes AI Agent Demo")
    print("=" * 50)
    
    async with KubernetesAIAgent() as agent:
        # 1. Health Check
        print("\n1. 🔍 Performing Health Check...")
        health = await agent.health_check()
        print(f"Cluster Health: {health['cluster_health'].upper()}")
        
        if health['issues']:
            print("Issues found:")
            for issue in health['issues']:
                print(f"  - {issue}")
        
        if health['recommendations']:
            print("Recommendations:")
            for rec in health['recommendations']:
                print(f"  - {rec}")
        
        # 2. Performance Diagnosis
        print("\n2. 🔍 Diagnosing Performance Issues...")
        diagnosis = await agent.diagnose_performance_issues()
        
        if diagnosis['issues']:
            print("Performance issues found:")
            for issue in diagnosis['issues']:
                print(f"  - {issue}")
        
        if diagnosis['recommendations']:
            print("Recommendations:")
            for rec in diagnosis['recommendations']:
                print(f"  - {rec}")
        
        # 3. Scaling Analysis
        print("\n3. 📊 Analyzing Scaling Needs...")
        scaling = await agent.auto_scale_recommendation()
        
        print("Scaling recommendations:")
        for rec in scaling['recommendations']:
            print(f"  - {rec}")
        
        # 4. Dashboard Links
        print("\n4. 📊 Generating Dashboard Links...")
        dashboards = await agent.generate_dashboard_links()
        
        print("Available dashboards:")
        for dashboard in dashboards['dashboards']:
            print(f"  - {dashboard['name']}: {dashboard['url']}")
    
    print("\n✅ AI Agent Demo Complete!")

if __name__ == "__main__":
    asyncio.run(main())
