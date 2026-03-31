# ForgeAI — Production Deployment Guide

> **Author:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## Option 1 — Docker Compose (Recommended for Single Server)

```bash
# 1. Clone the repo on your server
git clone https://github.com/hassansaleem-aptly/forge-ai.git
cd forge-ai

# 2. Configure environment
cp .env.template .env
# Edit .env — set OPENAI_API_KEY (or ANTHROPIC_API_KEY)

# 3. Start API + Redis
docker compose up -d

# 4. Verify health
curl http://localhost:8000/health
```

The API is available at `http://your-server:8000`.

---

## Option 2 — Bare Metal with Uvicorn

```bash
poetry install --only main
poetry run uvicorn api.app:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4 \
    --log-level info
```

---

## Option 3 — Kubernetes

A minimal deployment manifest:

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: forge-ai
spec:
  replicas: 2
  selector:
    matchLabels:
      app: forge-ai
  template:
    metadata:
      labels:
        app: forge-ai
    spec:
      containers:
        - name: forge-ai
          image: ghcr.io/hassansaleem-aptly/forge-ai:latest
          ports:
            - containerPort: 8000
          envFrom:
            - secretRef:
                name: forge-ai-secrets
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 30
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 10
```

---

## Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass         http://127.0.0.1:8000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 120s;   # generation jobs can take up to 2 minutes
    }
}
```

---

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | ✅ (or Anthropic) | OpenAI API key |
| `ANTHROPIC_API_KEY` | | Anthropic API key |
| `AZURE_OPENAI_API_KEY` | | Azure OpenAI key |
| `AZURE_OPENAI_ENDPOINT` | | Azure endpoint URL |
| `LOG_LEVEL` | | `DEBUG` / `INFO` / `WARNING` (default: `INFO`) |
| `LOG_FORMAT` | | `text` (dev) or `json` (production log aggregation) |
| `FORGEAI_HOST` | | Bind host (default: `0.0.0.0`) |
| `FORGEAI_PORT` | | Bind port (default: `8000`) |
| `REDIS_URL` | | Redis URL for `RedisSessionStore` (default: in-memory) |

---

## Production Checklist

- [ ] Set `LOG_FORMAT=json` for structured log aggregation (Datadog, CloudWatch, etc.)
- [ ] Replace in-memory `SessionStore` with `RedisSessionStore` for multi-instance deployments
- [ ] Restrict `allow_origins` in `api/app.py` to your frontend domain
- [ ] Add API key authentication middleware before going public
- [ ] Run behind Nginx or Caddy with TLS termination
- [ ] Set `--workers 4` (or more) for multi-core machines
- [ ] Configure Prometheus scraping via `docker compose --profile monitoring up`
- [ ] Set resource limits in docker-compose (`mem_limit`, `cpus`)
- [ ] Rotate API keys regularly — never commit `.env` to git

---

## Monitoring with Prometheus + Grafana

```bash
docker compose --profile monitoring up -d
```

- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000` (default password: `admin`)

Import the ForgeAI dashboard from `monitoring/grafana/dashboards/`.
