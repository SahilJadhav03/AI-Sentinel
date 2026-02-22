# AI Sentinel Enterprise Scaling & Hardening Guide

## Overview

This guide covers enterprise deployment of AI Sentinel with multi-provider LLM support, async processing, and production-grade infrastructure.

---

## Quick Start

### Local Development (Ollama)

```bash
# 1. Install Ollama (free, local)
# Download from https://ollama.ai/

# 2. Pull a model
ollama pull llama3

# 3. Create .env
cp .env.enterprise.example .env

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run
uvicorn app.main:app --reload
```

### Production (Docker Compose)

```bash
# Start all services
docker compose up -d

# View logs
docker compose logs -f api

# Check health
curl http://localhost:8000/health
```

---

## LLM Provider Configuration

### Provider Priority

| Provider | Cost | Setup | Use Case |
|----------|------|-------|----------|
| **Ollama** | Free | Local install | Development, air-gapped |
| **Together.ai** | Free tier | API key | Cloud, free models |
| **OpenAI** | Paid | API key | Production, GPT models |

### Environment Variables

```env
# Primary provider (ollama, together, openai)
LLM_PROVIDER=ollama

# Ollama (local)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_DEFAULT_MODEL=llama3

# Together.ai (free tier)
TOGETHER_API_KEY=your-key
TOGETHER_DEFAULT_MODEL=meta-llama/Llama-3-8b-chat-hf

# OpenAI (paid)
OPENAI_API_KEY=sk-...
OPENAI_DEFAULT_MODEL=gpt-3.5-turbo
```

### Fallback Chain

The system automatically falls back through providers:

```
Ollama (if running) → Together.ai (if key set) → OpenAI (if key set)
```

---

## Infrastructure

### Docker Services

| Service | Port | Purpose |
|---------|------|---------|
| api | 8000 | FastAPI gateway |
| ollama | 11434 | Local LLM server |
| db | 5432 | PostgreSQL |
| redis | 6379 | Cache, rate limiting |
| celery-worker | - | Background tasks |
| prometheus | 9090 | Metrics |
| grafana | 3000 | Dashboards |

### Start Services

```bash
# All services
docker compose up -d

# Core only (no monitoring)
docker compose up -d api db redis ollama

# With monitoring
docker compose --profile monitoring up -d
```

---

## Security

### Rate Limiting

```env
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100  # per minute
```

### Authentication

```bash
# API Key auth
curl -H "X-API-Key: your-key" http://localhost:8000/v1/completion

# JWT auth
curl -H "Authorization: Bearer <token>" http://localhost:8000/v1/completion
```

### Secrets Management

1. **Development**: `.env` file
2. **Docker**: Docker secrets (`/run/secrets/`)
3. **Production**: Vault, AWS Secrets Manager

---

## Observability

### Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/health` | Service health check |
| `/v1/providers` | LLM provider status |
| `/v1/stats` | Aggregate statistics |
| `/metrics` | Prometheus metrics |

### Grafana Dashboards

Access at `http://localhost:3000` (admin/admin)

### Key Metrics

- `llm_requests_total` - Request count by provider
- `llm_latency_seconds` - Response time histogram
- `security_blocks_total` - Blocked requests
- `risk_score_distribution` - Risk score buckets

---

## Background Tasks (Celery)

### Available Tasks

```python
# Async logging
log_to_database.delay(audit_data)

# Deferred analysis
recheck_hallucination.delay(log_id, response, prompt)

# Scheduled metrics
compute_risk_metrics.delay()
```

### Run Worker

```bash
celery -A app.workers.celery_app worker --loglevel=info
```

---

## Load Testing

### Run Tests

```bash
# Install Locust
pip install locust

# Interactive mode (web UI on :8089)
locust -f tests/load/locustfile.py --host http://localhost:8000

# CLI mode
locust -f tests/load/locustfile.py --users 50 --spawn-rate 5 --run-time 15m --host http://localhost:8000 --headless
```

### Test Scenarios

| Scenario | Users | Target |
|----------|-------|--------|
| Baseline | 10 | p95 < 500ms |
| Normal | 50 | p95 < 1s |
| Peak | 200 | p95 < 2s |
| Stress | 500 | No crash |

---

## CI/CD

### Pre-commit Setup

```bash
pip install pre-commit
pre-commit install
```

### GitHub Actions

Automatic on push:
- Linting (Black, isort, Flake8)
- Security scan (Bandit, Safety)
- Tests with 70% coverage minimum
- Docker build

---

## Troubleshooting

### Ollama Not Connecting

```bash
# Check if running
curl http://localhost:11434/api/tags

# Pull model
ollama pull llama3
```

### Database Errors

```bash
# Check PostgreSQL
docker compose logs db

# Reset database
docker compose down -v
docker compose up -d db
```

### Rate Limit Exceeded

Wait 60 seconds or adjust `RATE_LIMIT_REQUESTS`.

---

## API Reference

### POST /v1/completion

```json
{
  "prompt": "What is AI?",
  "model": "llama3",
  "temperature": 0.7,
  "max_tokens": 500
}
```

Response includes security analysis:

```json
{
  "response": "...",
  "provider": "ollama",
  "security": {
    "blocked": false,
    "risk_score": 0.2,
    "severity": "low"
  }
}
```

### GET /v1/providers

Lists all providers and their availability.

### GET /v1/stats

Aggregate statistics including block rate and response times.
