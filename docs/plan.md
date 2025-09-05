EADME.md
K8s + Prometheus + Grafana MCP Server

Overview

This project implements an MCP server that exposes safe, read-first tools for Kubernetes diagnostics and Prometheus queries, returning Grafana dashboard links for fast operator context; it adheres to the Model Context Protocol so any MCP-capable agent can “ask” the cluster questions in a standardized way.

The server runs in-cluster or externally, using Kubernetes client libraries for resource reads, Prometheus HTTP API for PromQL, and Grafana mappings for dashboards; optional gated write actions (scale, rollout restart) can be enabled via policy.

Key features

Read-only Kubernetes introspection: list pods, logs, describe deployments, events, and recent rollouts, using least-privilege RBAC; responses are normalized to small JSON payloads the agent can digest.

Prometheus integration: instant and range queries via HTTP API, with curated PromQL snippets for error rate, latency, OOM kills, saturation, and HPA activity; includes basic result shaping and downsampling controls.

Grafana context: generate canonical dashboard links for clusters/namespaces/workloads (uses stock Kubernetes dashboards by default or a mapping file to custom UIDs/panels) to speed triage; compatible with existing Grafana deployments.

MCP compliance: declares tools and schemas so agents can enumerate capabilities and call tools with typed inputs/outputs; supports stdio and HTTP transport modes per the MCP spec.

Who is this for

SREs, platform engineers, and developers who want a chat/agent interface to clustered telemetry with safe guardrails, consistent outputs, and “zero-to-insight” workflows; it complements, not replaces, kubectl and dashboards.

Quick start

Dependencies: Kubernetes with Prometheus and Grafana reachable, Helm v3, and an MCP-capable agent (e.g., Claude Code) for interactive testing; Prometheus Operator or a managed Prometheus is acceptable as long as the HTTP API is accessible.

Install: helm install mcp-k8s ./charts/mcp-k8s --set prometheus.url=http://prometheus:9090 --set grafana.url=https://grafana.example.com; this deploys the server, RBAC, and service with read-only defaults and in-cluster auth.

docs/ARCHITECTURE.md
System design

MCP layer: The service implements an MCP server that registers a tool catalog and executes tool calls; each tool encodes input/output schemas and is exposed to the agent via MCP’s discovery and invocation flows.

Adapters:

Kubernetes adapter uses the official client library to call CoreV1 and AppsV1 APIs (list pods, get events, describe deployments) and wraps responses into compact JSON summaries; supports in-cluster config and kubeconfig.

Prometheus adapter hits /api/v1/query and /api/v1/query_range endpoints; it validates PromQL, enforces step ranges, and limits time windows to protect the backend.

Grafana adapter maps a workload to one or more dashboard URLs using a configuration mapping; it also supports returning predefined dashboard UIDs (for embedding) or signed panel links depending on org setup.

Data flow

An agent calls MCP tool “why_slow” with a workload selector; the server runs a playbook of sub-tools: list pods + events, PromQL for error/latency, and returns a summary with evidence and Grafana links; no writes are performed unless explicitly enabled and approved.

Transport and deployment modes

In-cluster: Run as a Deployment using a ServiceAccount with a read-only ClusterRole; the adapter uses config.load_incluster_config() for authentication; Prometheus URL is typically http://prometheus-operated:9090 or a service DNS; Grafana is via internal URL or ingress.

External: Run locally or as a VM/container with KUBECONFIG and environment variables pointing to Prometheus and Grafana; ensure network access and API tokens for Grafana if needed; MCP can use HTTP or stdio transport.

Scaling and performance

The server is stateless and horizontally scalable; a small in-memory cache can coalesce repeated PromQL queries with identical parameters; HPA can be enabled based on CPU/RAM and request rate.

docs/TOOLS.md
Tool catalog (inputs/outputs)

get_pods(namespace, selector?): Returns pods with fields: name, phase, restarts, age, node, container states; selector supports label queries like app=orders; errors include validation messages.

get_pod_logs(namespace, pod, container?, tailLines?): Streams or returns last N lines; default tail is 500; includes timestamp truncation and size cap to protect the agent context.

describe_deployment(namespace, name): Summarizes replicas, updated/available, conditions, image versions, and last rollout timestamp (derived from annotations/events) for compact agent consumption.

get_events(namespace?, kind?, name?): Returns recent events (type, reason, message, count, lastTimestamp) filtered by namespace and optional involved object, assisting rapid incident triage.

promql_instant(query, time?): Validates and executes PromQL instant query; returns {resultType, result[]} structured as Prometheus does; time defaults to now; guards against disallowed functions if configured.

promql_range(query, start, end, step): Executes a range query with enforced max durations and minimum step; returns matrix results; supports downsampling options and partial windows detection.

grafana_link(kind, namespace, name): Returns a list of Grafana dashboard URLs (and optional panel IDs) for a workload; mapping is configurable by kind/namespace/name and falls back to standard Kubernetes dashboard.

why_slow(namespace, deployment): Composite diagnostic running get_pods, get_events, and promql_range for HTTP error rate/latency with recent rollout detection; returns a ranked hypothesis with evidence and dashboards.

Optional gated tools (disabled by default): scale_deployment(namespace, name, replicas) and rollout_restart(namespace, name); require WRITE_OPS_ENABLED=true and an approval token; they emit a dry-run diff before execution.

Schemas and constraints

Inputs are Pydantic models (or JSON Schema) with strict validations (regex for resource names, min/max for time windows, and whitelist for namespaces); errors include machine-readable codes and human messages.

Outputs are minimal, consistent, and omit large fields; logs are truncated by lines and bytes; Prometheus results mirror resultType to keep compatibility with common LLM parsers.

docs/SECURITY.md
RBAC and least privilege

Default ClusterRole allows get/list/watch for: pods, pods/log, deployments, replicasets, events; no create/update/delete; namespaced scope via allowlist; cluster-wide read is optional.

Namespaces and tools allowlists are configured via ConfigMap/values; the server denies calls that target disallowed namespaces or write-only tools when disabled.

Secrets and outbound policies

Prometheus URL and Grafana API key (if used) are mounted via Kubernetes Secrets; network policies restrict traffic to Prometheus/Grafana; logs redact tokens and sensitive fields.

Write operations policy

WRITE_OPS_ENABLED defaults to false; enabling requires an approval_token header in MCP calls and a policy mapping (who/what/where) in ConfigMap; server emits dry-run manifests for review before action.

Audit and observability

All tool calls are logged with actor metadata, parameters (sanitized), and timings; a /metrics endpoint exposes internal stats as Prometheus metrics for self-observation; a ServiceMonitor can scrape it.

docs/INSTALL.md
Prerequisites

A Kubernetes cluster with kubectl access; Prometheus reachable at an HTTP endpoint; Grafana accessible via URL; Helm v3; and an MCP-capable client to test (Claude Code or a compatible SDK).

Helm installation

helm repo add mcp-k8s https://example.com/helm; helm install mcp-k8s mcp-k8s/mcp-k8s --set prometheus.url=http://prometheus:9090 --set grafana.url=https://grafana.example.com; this deploys a Deployment, Service, RBAC, and ConfigMap with default tool allowlist and namespace allowlist.

Values allow toggling write operations, setting namespace allowlists, and specifying Grafana API keys; see docs/VALUES.yaml for all fields and defaults.

Local run

docker compose up with env: KUBECONFIG, PROMETHEUS_URL, GRAFANA_URL, GRAFANA_API_KEY; the server listens on localhost and exposes the MCP endpoint over HTTP; ensure Prometheus and Grafana URLs are reachable from the host.

docs/USAGE.md
Connecting an agent

In Claude Code or another MCP-aware tool, register the MCP server endpoint and fetch the tool catalog; verify tools like get_pods and promql_instant return data; tools include JSON schema for client-side validation.

Example investigations

Pod crashloop: Call get_pods with selector app=orders, then get_pod_logs for the crashing container; next, promql_range on container_restart_count rate to quantify instability; finish with grafana_link for time-correlated inspection.

Latency spike after rollout: describe_deployment to confirm rollout time; promql_range for p95 latency and error rate; get_events for HPA scaling; why_slow returns a consolidated hypothesis and links.

Capacity checks: promql_instant for node allocatable vs requested and saturation; if WRITE_OPS enabled, propose scale_up with dry-run diff for approval.

PromQL snippets (ready to paste)

Error rate (HTTP): sum(rate(http_requests_total{status=~"5.."}[5m])) by (service) over a window; adjust labels to match ingress/gateway metrics; use query_range for time series visualization.

Latency p95: histogram_quantile(0.95, sum by (le, service)(rate(http_request_duration_seconds_bucket[5m]))); confirm label schema in metrics; again use query_range.

OOM kills: increase(kube_pod_container_status_last_terminated_reason{reason="OOMKilled"}[1h]) by (pod); helpful for memory regressions.

docs/CONFIG.md
Environment variables

KUBECONFIG or in-cluster auth automatically when running inside Kubernetes; PROMETHEUS_URL (e.g., http://prometheus:9090); GRAFANA_URL and optionally GRAFANA_API_KEY if generating snapshots or authenticated links.

TOOL_ALLOWLIST and NAMESPACE_ALLOWLIST as comma-separated lists; WRITE_OPS_ENABLED (false by default) and APPROVAL_TOKEN if enabling gated actions.

Grafana dashboard mapping

A config file maps kind/namespace/name patterns to dashboard UIDs/URLs; if no match, the server returns the standard “Kubernetes cluster monitoring (via Prometheus)” dashboard with query parameters set to the namespace/workload.

docs/DEVELOPMENT.md
Tech stack

Python 3.11+, FastAPI + Uvicorn for HTTP/MCP endpoint; kubernetes Python client; Requests/HTTPX for Prometheus; Pydantic models for schemas; optional stdio transport for MCP if embedding in toolchains.

Local environment

make dev boots a virtualenv, installs deps, and runs uvicorn with hot reload; export KUBECONFIG and PROMETHEUS_URL; Dockerfile builds a non-root image with a read-only filesystem and drops NET_RAW.

Testing

Unit tests mock Kubernetes and Prometheus; E2E tests run in kind with kube-prometheus-stack and sample workloads; CI uses GitHub Actions to spin a kind cluster, deploy Prometheus, and run smoke tests against the server.

Coding notes

Use client caching (k8s client objects) and timeout budgets for API calls; cap logs/timeseries sizes; maintain consistent JSON shapes with a stable contract to reduce agent prompt variability.

docs/DEPLOYMENT.md
Containerization

Multi-stage Dockerfile: build → slim runtime; run as non-root with a read-only root FS; add healthcheck for tool_catalog endpoint; include minimal CA bundle if calling HTTPS endpoints.

Helm chart

templates: Deployment, Service, ConfigMap (policy and dashboards), Secret (Grafana key), ClusterRole/ClusterRoleBinding, NetworkPolicy, ServiceMonitor; values control URLs, tokens, RBAC scope, and write-op flags.

Example values: prometheus.url, grafana.url, grafana.apiKeySecret, rbac.readOnly=true, rbac.namespaces=["default","prod"], writeOps.enabled=false.

Observability and scaling

/metrics endpoint exposes internal metrics for scrape; attach HPA with CPU target and consider max replicas=3; enable in-memory cache for repetitive PromQL.

docs/ROADMAP.md
Planned versions

v1.0: Read-only tools, PromQL, Grafana links, Helm packaging, E2E smoke tests in kind; initial RBAC and namespace allowlists.

v1.1: “Why slow?” playbooks, change summarization since last rollout, best-effort anomaly flags (e.g., spike detectors on p95/error rate).

v1.2: Gated write ops with approval tokens, dry-run diffs, and policy constraints by namespace/team.

v1.3: Multi-cluster context switching and kubeconfig selection; Thanos/Cortex support for long-term metrics.

v1.4: Grafana snapshot generation and signed panel links for incidents; add linkouts to runbooks.

docs/EXAMPLES.md
Prometheus queries (curl)

Instant: curl -G "$PROMETHEUS_URL/api/v1/query" --data-urlencode 'query=up' returns an instant vector with target statuses used for quick health checks.

Range: curl -G "$PROMETHEUS_URL/api/v1/query_range" --data-urlencode 'query=rate(container_cpu_usage_seconds_total[5m])' --data-urlencode "start=2025-09-05T10:00:00Z" --data-urlencode "end=2025-09-05T11:00:00Z" --data-urlencode "step=30s" returns a matrix for CPU rate by container.

Kubernetes Python snippets

In-cluster listing: from kubernetes import client, config; config.load_incluster_config(); v1=client.CoreV1Api(); v1.list_namespaced_pod("default") to list pods in a namespace; the server uses similar calls wrapped in schemas and size limits.

Logs: v1.read_namespaced_pod_log(name, namespace, tail_lines=500) returns last lines; use timestamps and container selection to isolate noisy logs.

MCP concepts

Tools and discovery: The server publishes a tool catalog per MCP with JSON Schemas; clients enumerate and call tools with structured inputs, receiving structured outputs that agents can reason over.

Existing references: A Grafana MCP server and guides exist—useful for understanding dashboard linking and MCP patterns if you opt to compose multiple MCP servers.

docs/VALUES.yaml (Helm values)
prometheus: url: "http://prometheus:9090"; bearerTokenSecret: "" if Prometheus requires auth; timeoutMs: 10000 to protect backend.

grafana: url: "https://grafana.example.com"; apiKeySecret: ""; dashboards: mapping by kind/namespace/name to dashboard UIDs; defaultUid: "k8s-cluster-monitoring".

rbac: readOnly: true; namespaces: ["default","prod"]; clusterWideRead: false to constrain scope in shared clusters.

writeOps: enabled: false; approvalTokenSecret: ""; allowedActions: ["scale_deployment","rollout_restart"] gated by namespace policy.

server: replicas: 1; resources: requests: {cpu: "100m", memory: "128Mi"}; limits: {cpu: "500m", memory: "512Mi"}; nodeSelector/tolerations optional.

Repository structure
mcp_server/

app.py: FastAPI app providing MCP discovery, tool list, and tool invocation endpoints; includes health and metrics endpoints.

adapters/k8s.py: Kubernetes client wrapper (list pods/logs, events, describe deployments) with schema transforms and size limits.

adapters/prom.py: Prometheus query functions (instant/range) with time window checks, step normalization, and HTTP error handling.

adapters/grafana.py: URL/UID mapping logic and link builders; optional API calls for panel snapshots if API key set.

schemas/*.py: Pydantic models for tool inputs/outputs aligned to MCP tool definitions; includes error models.

security/policy.py: Namespace/tool allowlists and optional approval token checks for write ops; audit logging.

rbac/rbac.yaml: ClusterRole/ClusterRoleBinding and ServiceAccount templates applied by Helm.

charts/mcp-k8s/ (Helm chart with templates for Deployment, Service, ConfigMap, Secret, RBAC, NetworkPolicy, ServiceMonitor).

docs/ (files above: README, ARCHITECTURE, TOOLS, SECURITY, INSTALL, USAGE, CONFIG, DEVELOPMENT, DEPLOYMENT, ROADMAP, EXAMPLES).

examples/ (curl scripts for Prometheus, sample MCP tool requests/responses, kube snippets).

Dockerfile, docker-compose.yml, Makefile: production build, local compose with envs, and dev targets; image uses non-root and read-only FS.

Additional notes
You can compose this server with an existing Grafana MCP server to offload dashboard operations and keep this project focused on K8s/PromQL; Grafana’s MCP examples show how tooling and discovery work.

For long-term metrics or multi-cluster, integrate with Thanos/Cortex and add a cluster label to queries, keeping inputs explicit; ensure step and time-window constraints to maintain performance.

Consider shipping “playbook tools” that combine multiple queries and return one concise paragraph plus links; this tends to be more useful to agents than raw lists of metrics.