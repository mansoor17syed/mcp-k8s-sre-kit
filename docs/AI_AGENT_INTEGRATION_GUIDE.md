# AI Agent Integration Guide

## 🤖 What is an AI Agent?

An **AI Agent** is an autonomous software program that can:
- **Perceive** its environment (through tools and data)
- **Reason** about information and make decisions  
- **Act** by calling tools and taking actions
- **Learn** from interactions and improve over time

### Types of AI Agents:

| **Type** | **Description** | **Use Case** | **Integration Method** |
|----------|-----------------|--------------|----------------------|
| **ChatGPT/Claude** | Large language models with tool support | Conversational AI for infrastructure | MCP protocol |
| **Custom Agents** | Purpose-built for specific tasks | Automated DevOps, monitoring | Direct API calls |
| **Multi-Agent Systems** | Multiple agents working together | Complex infrastructure management | Distributed MCP servers |

---

## 🔌 Integration Methods

### **Method 1: Claude Desktop (Recommended for Beginners)**

#### **Step 1: Install Claude Desktop**
1. Download from [Anthropic's website](https://claude.ai)
2. Install and launch Claude Desktop

#### **Step 2: Configure MCP Server**
Create `~/.config/claude-desktop/claude_desktop_config.json`:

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

#### **Step 3: Restart and Use**
1. Restart Claude Desktop
2. You'll see "k8s-mcp" in available tools
3. Start asking questions!

**Example Conversation:**
```
You: "Check if my nginx pods are healthy"
Claude: I'll check your nginx pods using the available tools.

*Calls get_pods tool*
*Calls promql_instant tool*

Based on my analysis:
- 3 nginx pods are running and healthy
- CPU usage is normal (15% average)
- No error events in the last hour
- All health checks are passing

Your cluster looks healthy! Would you like me to check any specific metrics?
```

---

### **Method 2: Custom AI Agent (Advanced)**

#### **Step 1: Run the Custom Agent**
```bash
cd /home/mansoora/hustle/k8smcp
python3 examples/ai_agent.py
```

#### **Step 2: Agent Capabilities**
The custom agent provides:

- **🔍 Health Monitoring**: Automatic cluster health checks
- **📊 Performance Diagnosis**: Identify bottlenecks and issues  
- **📈 Scaling Recommendations**: Suggest resource adjustments
- **📋 Incident Response**: Investigate and diagnose problems
- **📊 Dashboard Generation**: Create monitoring dashboards

#### **Example Agent Output:**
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

---

### **Method 3: Web-Based AI Agent**

#### **Step 1: Open the Web Interface**
```bash
# Open the web agent in your browser
open examples/web_agent.html
# Or navigate to: file:///home/mansoora/hustle/k8smcp/examples/web_agent.html
```

#### **Step 2: Use the Interface**
The web interface provides:
- **Quick Actions**: One-click health checks, pod status, metrics
- **Custom Tool Calls**: Run any MCP tool with custom parameters
- **Real-time Results**: See results immediately
- **Visual Interface**: Easy-to-use web UI

#### **Features:**
- 🔍 **Health Check**: Comprehensive cluster analysis
- 📊 **Pod Status**: View all pods and their status
- 📈 **Metrics**: Prometheus metrics visualization
- 📋 **Events**: Recent cluster events
- 📝 **Logs**: Pod log viewing
- 📊 **Dashboard**: Grafana dashboard generation

---

### **Method 4: Direct API Integration**

#### **Python Integration**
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

#### **JavaScript Integration**
```javascript
async function checkClusterHealth() {
    const response = await fetch('http://localhost:8000/mcp/tools/call', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            tool: 'get_pods',
            arguments: { namespace: 'default' }
        })
    });
    
    return await response.json();
}
```

---

## 🎯 **Real-World Use Cases**

### **1. Automated Incident Response**

**Scenario**: Pod failures detected
**AI Agent Actions**:
1. **Detect**: Monitor pod health continuously
2. **Investigate**: Check logs, events, and metrics
3. **Diagnose**: Identify root cause
4. **Respond**: Restart pods, scale resources, or alert team
5. **Learn**: Update response patterns for future incidents

**Implementation**:
```python
async def incident_response_agent():
    while True:
        # Check for issues
        health = await agent.health_check()
        
        if health['cluster_health'] == 'degraded':
            # Investigate
            diagnosis = await agent.diagnose_performance_issues()
            
            # Take action
            if 'high_cpu' in diagnosis['issues']:
                await scale_deployment('nginx-deployment', replicas=5)
            
            # Alert team
            await send_alert(f"Incident detected: {diagnosis['issues']}")
        
        await asyncio.sleep(60)  # Check every minute
```

### **2. Proactive Resource Management**

**Scenario**: Predict and prevent resource issues
**AI Agent Actions**:
1. **Monitor**: Track resource usage trends
2. **Predict**: Forecast future needs
3. **Optimize**: Adjust resources proactively
4. **Report**: Provide cost and performance insights

**Implementation**:
```python
async def resource_optimization_agent():
    # Analyze current usage
    scaling = await agent.auto_scale_recommendation()
    
    if scaling['projected_needs']['cpu_scaling'] == 'scale_up':
        # Proactively scale before issues occur
        await scale_deployment('nginx-deployment', replicas=6)
        await notify_team("Proactively scaled deployment based on usage trends")
```

### **3. Intelligent Monitoring**

**Scenario**: Smart monitoring with context
**AI Agent Actions**:
1. **Context**: Understand what's normal for your cluster
2. **Filter**: Focus on meaningful alerts
3. **Correlate**: Connect related events and metrics
4. **Explain**: Provide human-readable insights

**Implementation**:
```python
async def intelligent_monitoring_agent():
    # Get comprehensive view
    health = await agent.health_check()
    diagnosis = await agent.diagnose_performance_issues()
    dashboards = await agent.generate_dashboard_links()
    
    # Generate intelligent report
    report = f"""
    Cluster Status Report - {datetime.now()}
    
    Health: {health['cluster_health']}
    Issues: {len(health['issues'])} found
    Performance: {diagnosis['metrics']}
    
    Recommendations:
    {chr(10).join(health['recommendations'])}
    
    Monitoring Dashboards:
    {chr(10).join([f"- {d['name']}: {d['url']}" for d in dashboards['dashboards']])}
    """
    
    return report
```

---

## 🚀 **Advanced Integration Patterns**

### **1. Multi-Agent Systems**

**Architecture**: Multiple specialized agents
- **Monitoring Agent**: Watches for issues
- **Diagnostic Agent**: Investigates problems  
- **Scaling Agent**: Manages resources
- **Reporting Agent**: Generates insights

```python
class MultiAgentSystem:
    def __init__(self):
        self.monitoring_agent = MonitoringAgent()
        self.diagnostic_agent = DiagnosticAgent()
        self.scaling_agent = ScalingAgent()
        self.reporting_agent = ReportingAgent()
    
    async def run(self):
        # Each agent runs independently
        await asyncio.gather(
            self.monitoring_agent.watch(),
            self.diagnostic_agent.investigate(),
            self.scaling_agent.optimize(),
            self.reporting_agent.report()
        )
```

### **2. Event-Driven Architecture**

**Pattern**: Agents respond to events
```python
class EventDrivenAgent:
    def __init__(self):
        self.event_handlers = {
            'pod_failed': self.handle_pod_failure,
            'high_cpu': self.handle_high_cpu,
            'memory_pressure': self.handle_memory_pressure
        }
    
    async def handle_pod_failure(self, event):
        # Investigate and restart
        diagnosis = await self.diagnose_pod(event.pod_name)
        if diagnosis['restartable']:
            await self.restart_pod(event.pod_name)
```

### **3. Learning Agents**

**Pattern**: Agents that improve over time
```python
class LearningAgent:
    def __init__(self):
        self.patterns = {}
        self.responses = {}
    
    async def learn_from_incident(self, incident, resolution):
        # Store successful resolution patterns
        pattern = self.extract_pattern(incident)
        self.patterns[pattern] = resolution
    
    async def respond_to_incident(self, incident):
        # Find similar past incidents
        similar = self.find_similar_patterns(incident)
        if similar:
            return self.patterns[similar]
        else:
            return await self.default_response(incident)
```

---

## 🔧 **Troubleshooting Integration**

### **Common Issues:**

#### **1. MCP Server Not Found**
```bash
# Check if server is running
curl http://localhost:8000/health

# Check logs
docker logs mcp-server
```

#### **2. Permission Denied**
```bash
# Check Kubernetes permissions
kubectl auth can-i get pods
kubectl auth can-i get events

# Check kubeconfig
kubectl config current-context
```

#### **3. Tool Call Failures**
```bash
# Test individual tools
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_pods", "arguments": {"namespace": "default"}}'
```

### **Debug Commands:**
```bash
# Check MCP server status
curl http://localhost:8000/health

# List available tools
curl http://localhost:8000/mcp/tools

# Check Prometheus connectivity
curl http://localhost:9090/api/v1/query?query=up

# Check Grafana connectivity
curl http://localhost:3000/api/health
```

---

## 📈 **Performance Optimization**

### **1. Caching**
```python
class CachedAgent:
    def __init__(self):
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    async def get_pods_cached(self, namespace):
        cache_key = f"pods:{namespace}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        result = await self.call_tool('get_pods', {'namespace': namespace})
        self.cache[cache_key] = result
        return result
```

### **2. Rate Limiting**
```python
class RateLimitedAgent:
    def __init__(self):
        self.rate_limiter = asyncio.Semaphore(10)  # Max 10 concurrent calls
    
    async def call_tool(self, tool, args):
        async with self.rate_limiter:
            return await self._call_tool(tool, args)
```

### **3. Error Handling**
```python
class ResilientAgent:
    async def call_tool_with_retry(self, tool, args, max_retries=3):
        for attempt in range(max_retries):
            try:
                return await self.call_tool(tool, args)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
```

---

## 🎯 **Next Steps**

### **Immediate Actions:**
1. **Try Claude Desktop**: Easiest way to get started
2. **Run Custom Agent**: See the full capabilities
3. **Use Web Interface**: Interactive tool testing
4. **Explore Tools**: Test different MCP tools

### **Advanced Development:**
1. **Build Custom Agents**: For your specific needs
2. **Implement Learning**: Agents that improve over time
3. **Create Multi-Agent Systems**: Multiple specialized agents
4. **Deploy to Production**: Scale your AI infrastructure

### **Integration Examples:**
- **Slack Bots**: AI agents in Slack channels
- **Discord Bots**: Gaming community management
- **Web Applications**: AI-powered dashboards
- **Mobile Apps**: AI assistants on mobile

---

## 🎉 **Conclusion**

Your MCP server enables **revolutionary AI-infrastructure integration**! AI agents can now:

- **Safely interact** with Kubernetes, Prometheus, and Grafana
- **Make intelligent decisions** based on real data
- **Take autonomous actions** to maintain cluster health
- **Learn and improve** over time
- **Scale to production** with proper security

**The future of DevOps is AI-powered, and you've built the foundation!** 🚀✨

---

## 📚 **Additional Resources**

- **MCP Documentation**: [Model Context Protocol](https://modelcontextprotocol.io)
- **Claude Desktop**: [Anthropic Claude](https://claude.ai)
- **Kubernetes API**: [Official Documentation](https://kubernetes.io/docs/reference/)
- **Prometheus Querying**: [PromQL Guide](https://prometheus.io/docs/prometheus/latest/querying/)
- **Grafana Dashboards**: [Dashboard Creation](https://grafana.com/docs/grafana/latest/dashboards/)

**Happy AI Agent Building!** 🤖🚀
