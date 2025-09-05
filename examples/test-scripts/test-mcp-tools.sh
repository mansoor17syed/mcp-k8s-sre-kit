#!/bin/bash
# Test script for MCP tools

set -e

# Configuration
MCP_SERVER_URL="http://localhost:8000"
NAMESPACE="default"
DEPLOYMENT="nginx-deployment"

echo "🧪 Testing K8s MCP Server Tools"
echo "================================"

# Test 1: Health check
echo "1. Testing health check..."
curl -s "$MCP_SERVER_URL/health" | jq '.'
echo ""

# Test 2: Get tools catalog
echo "2. Testing tools catalog..."
curl -s "$MCP_SERVER_URL/mcp/tools" | jq '.tools[] | {name: .name, description: .description}'
echo ""

# Test 3: Get pods
echo "3. Testing get_pods tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"get_pods\",
    \"arguments\": {
      \"namespace\": \"$NAMESPACE\"
    }
  }" | jq '.'
echo ""

# Test 4: Get pod logs
echo "4. Testing get_pod_logs tool..."
POD_NAME=$(kubectl get pods -n $NAMESPACE -l app=nginx -o jsonpath='{.items[0].metadata.name}')
if [ -n "$POD_NAME" ]; then
  curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
    -H "Content-Type: application/json" \
    -d "{
      \"tool\": \"get_pod_logs\",
      \"arguments\": {
        \"namespace\": \"$NAMESPACE\",
        \"pod_name\": \"$POD_NAME\",
        \"tail_lines\": 10
      }
    }" | jq '.'
else
  echo "No nginx pods found, skipping pod logs test"
fi
echo ""

# Test 5: Describe deployment
echo "5. Testing describe_deployment tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"describe_deployment\",
    \"arguments\": {
      \"namespace\": \"$NAMESPACE\",
      \"name\": \"$DEPLOYMENT\"
    }
  }" | jq '.'
echo ""

# Test 6: Get events
echo "6. Testing get_events tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"get_events\",
    \"arguments\": {
      \"namespace\": \"$NAMESPACE\",
      \"kind\": \"Pod\",
      \"limit\": 10
    }
  }" | jq '.'
echo ""

# Test 7: PromQL instant query
echo "7. Testing promql_instant tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"promql_instant\",
    \"arguments\": {
      \"query\": \"up\"
    }
  }" | jq '.'
echo ""

# Test 8: PromQL range query
echo "8. Testing promql_range tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"promql_range\",
    \"arguments\": {
      \"query\": \"up\",
      \"start\": \"$(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ)\",
      \"end\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\",
      \"step\": \"1m\"
    }
  }" | jq '.'
echo ""

# Test 9: Grafana link
echo "9. Testing grafana_link tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"grafana_link\",
    \"arguments\": {
      \"kind\": \"Deployment\",
      \"namespace\": \"$NAMESPACE\",
      \"name\": \"$DEPLOYMENT\",
      \"time_range\": \"1h\"
    }
  }" | jq '.'
echo ""

# Test 10: Why slow diagnostic
echo "10. Testing why_slow tool..."
curl -s -X POST "$MCP_SERVER_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d "{
    \"tool\": \"why_slow\",
    \"arguments\": {
      \"namespace\": \"$NAMESPACE\",
      \"deployment\": \"$DEPLOYMENT\",
      \"time_range\": \"1h\"
    }
  }" | jq '.'
echo ""

echo "✅ All tests completed!"
