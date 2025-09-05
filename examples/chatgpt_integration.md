# ChatGPT/Claude Integration with MCP Server

## Method 1: Claude Desktop with MCP

### Step 1: Install Claude Desktop
1. Download Claude Desktop from [Anthropic's website](https://claude.ai)
2. Install and launch Claude Desktop

### Step 2: Configure MCP Server
Create a configuration file at `~/.config/claude-desktop/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "k8s-mcp": {
      "command": "python",
      "args": [
        "-m", "uvicorn", 
        "src.mcp_server.main:app", 
        "--host", "0.0.0.0", 
        "--port", "8000"
      ],
      "cwd": "/home/mansoora/hustle/k8smcp",
      "env": {
        "KUBECONFIG_PATH": "/home/mansoora/.kube/config",
        "PROMETHEUS_URL": "http://localhost:9090",
        "GRAFANA_URL": "http://localhost:3000",
        "ALLOWED_NAMESPACES": "default,monitoring"
      }
    }
  }
}
```

### Step 3: Restart Claude Desktop
1. Close Claude Desktop
2. Restart it
3. You should see "k8s-mcp" in the available tools

### Step 4: Start Using
```
You: "Check the health of my Kubernetes cluster"
Claude: I'll check your cluster health using the available tools.

*Calls get_pods tool*
*Calls promql_instant tool*
*Calls get_events tool*

Based on my analysis:
- 3 nginx pods are running and healthy
- 95% of services are up and running
- No recent error events found
- Cluster appears to be in good health

Would you like me to check any specific metrics or investigate further?
```

## Method 2: ChatGPT with MCP Plugin

### Step 1: Install MCP Plugin
1. Go to ChatGPT settings
2. Enable "MCP Server" plugin
3. Add your MCP server URL: `http://localhost:8000`

### Step 2: Configure Server
Make sure your MCP server is running:
```bash
cd /home/mansoora/hustle/k8smcp
python3 -m uvicorn src.mcp_server.main:app --host 0.0.0.0 --port 8000
```

### Step 3: Start Using
```
You: "Show me the logs from my nginx pods"
ChatGPT: I'll retrieve the logs from your nginx pods.

*Calls get_pods tool to find nginx pods*
*Calls get_pod_logs tool for each pod*

Here are the recent logs from your nginx pods:

Pod: nginx-deployment-744978647c-hnvjp
- Health check probes are successful
- No errors in the logs
- Pod is running normally

Pod: nginx-deployment-744978647c-lzcfx
- Similar healthy status
- No issues detected

Would you like me to check any specific time range or filter the logs?
```

## Method 3: Custom AI Agent (Advanced)

### Step 1: Run the Custom Agent
```bash
cd /home/mansoora/hustle/k8smcp
python3 examples/ai_agent.py
```

### Step 2: Agent Capabilities
The custom agent can:
- **Health Monitoring**: Check cluster health automatically
- **Performance Diagnosis**: Identify performance issues
- **Scaling Recommendations**: Suggest resource scaling
- **Dashboard Generation**: Create monitoring dashboards
- **Incident Response**: Investigate and diagnose problems

### Example Agent Output:
```
🤖 Starting Kubernetes AI Agent Demo
==================================================

1. 🔍 Performing Health Check...
✅ All 3 pods are healthy
✅ 95.0% of services are healthy
✅ No recent error events found
Cluster Health: HEALTHY

2. 🔍 Diagnosing Performance Issues...
✅ No performance issues detected
Current metrics look good

3. 📊 Analyzing Scaling Needs...
CPU usage is optimal - no scaling needed
Memory usage is within normal ranges

4. 📊 Generating Dashboard Links...
Available dashboards:
  - Kubernetes Pod Overview: http://localhost:3000/d/kubernetes-pods
  - Resource Usage: http://localhost:3000/d/resource-usage
  - Pod Health: http://localhost:3000/d/pod-health

✅ AI Agent Demo Complete!
```

## Method 4: API Integration

### Direct API Calls
You can also integrate the MCP server directly into your applications:

```python
import httpx
import asyncio

async def check_cluster_health():
    async with httpx.AsyncClient() as client:
        # Get pod status
        pods_response = await client.post(
            "http://localhost:8000/mcp/tools/call",
            json={"tool": "get_pods", "arguments": {"namespace": "default"}}
        )
        
        # Get metrics
        metrics_response = await client.post(
            "http://localhost:8000/mcp/tools/call",
            json={"tool": "promql_instant", "arguments": {"query": "up"}}
        )
        
        return {
            "pods": pods_response.json(),
            "metrics": metrics_response.json()
        }

# Usage
health_data = asyncio.run(check_cluster_health())
```

## Troubleshooting

### Common Issues:

1. **MCP Server Not Found**
   - Ensure the server is running on port 8000
   - Check firewall settings
   - Verify the configuration file path

2. **Permission Denied**
   - Check Kubernetes RBAC permissions
   - Verify kubeconfig file
   - Ensure namespace access

3. **Tool Call Failures**
   - Check server logs: `docker logs mcp-server`
   - Verify Prometheus/Grafana connectivity
   - Test individual tools manually

### Debug Commands:
```bash
# Check MCP server health
curl http://localhost:8000/health

# List available tools
curl http://localhost:8000/mcp/tools

# Test a tool call
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_pods", "arguments": {"namespace": "default"}}'
```

## Next Steps

1. **Start Simple**: Try the Claude Desktop integration first
2. **Explore Tools**: Test different MCP tools with the AI
3. **Build Custom**: Create your own AI agent for specific needs
4. **Scale Up**: Deploy to production with proper security

The MCP server makes it possible for AI agents to safely and intelligently manage your Kubernetes infrastructure! 🚀
