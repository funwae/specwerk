# Deployment

This document describes how to deploy SpecWerk in different environments.

---

## 1. Components to Deploy

- **SpecWerk Runtime**
- **SpecWerk Studio (GUI)**
- **Tools (MCP servers or internal tools)**

---

## 2. Docker Containers

MVP images:

1. `specwerk-runtime`
   - Python app with runtime and HTTP API.
   - Mounts:
     - `specs/` (read-only)
     - `runs/` (for logs)

2. `specwerk-gui`
   - Node/Next.js app compiled to static assets.
   - Served via:
     - Embedded server, or
     - Nginx / any static hosting

Tools:

- Separate containers per MCP server (e.g., `tool-erp-mcp`, `tool-bank-mcp`).

---

## 3. Local Development

```bash
# Start runtime
docker run --rm \
  -v $(pwd)/specs:/app/specs:ro \
  -v $(pwd)/runs:/app/runs \
  -p 8000:8000 \
  specwerk-runtime

# Start GUI
docker run --rm \
  -e API_BASE_URL=http://host.docker.internal:8000/api \
  -p 4173:4173 \
  specwerk-gui
```

Open `http://localhost:4173`.

---

## 4. Kubernetes Deployment

Minimal example:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: specwerk-runtime
spec:
  replicas: 2
  selector:
    matchLabels:
      app: specwerk-runtime
  template:
    metadata:
      labels:
        app: specwerk-runtime
    spec:
      containers:
        - name: runtime
          image: your-registry/specwerk-runtime:latest
          envFrom:
            - secretRef:
                name: specwerk-secrets
          volumeMounts:
            - name: specs
              mountPath: /app/specs
              readOnly: true
            - name: runs
              mountPath: /app/runs
      volumes:
        - name: specs
          configMap:
            name: specwerk-specs
        - name: runs
          persistentVolumeClaim:
            claimName: specwerk-runs-pvc
```

Expose via `Service` and `Ingress` as usual.

GUI:

* Deploy as separate `Deployment`, configure `API_BASE_URL` to point to the runtime.

---

## 5. Configuration

Key environment variables:

* `SPECWERK_SPECS_PATH` – directory with specs.
* `SPECWERK_RUN_LOG_PATH` – directory for run logs.
* `SPECWERK_MODEL_PROVIDER_*` – model provider credentials.
* `SPECWERK_MCP_REGISTRY_URL` – optional, for discovering MCP servers.

Configuration precedence:

1. CLI flags
2. Environment variables
3. Default values

---

## 6. Production Hardening

* Use TLS everywhere.
* Restrict access to:
  * Runtime API
  * GUI
  * Tool endpoints
* Integrate with your observability stack (metrics/logs/traces).
* Set up external cron or scheduler for recurring workflows.

---

## 7. Blue/Green and Rollbacks

Because:

* Specs are versioned.
* Tools are versioned.

You can:

* Deploy new versions in a **staging** environment.
* Run comparison tests.
* Promote to prod.

* Roll back by:
  * Reverting specs.
  * Deploying previous tool image versions.

