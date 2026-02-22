# AI Sentinel Testing Guide

## Quick Start

```powershell
# Run all tests
python run_tests.py all

# Run specific test types
python run_tests.py unit
python run_tests.py integration
python run_tests.py e2e
python run_tests.py security

# Run with coverage
python run_tests.py coverage

# Full suite (lint + scan + coverage)
python run_tests.py full
```

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures
├── unit/                    # Fast, isolated tests
│   └── test_filters.py      # Security filter tests
├── integration/             # Service integration tests
│   ├── test_api_integration.py
│   └── test_database.py
├── e2e/                     # Full user journey tests
│   └── test_user_journeys.py
├── security/                # Vulnerability tests
│   └── test_vulnerabilities.py
└── load/                    # Performance tests
    └── locustfile.py
```

## Test Markers

Use markers to run specific test categories:

```bash
pytest -m "unit"             # Unit tests only
pytest -m "integration"      # Integration tests
pytest -m "e2e"              # End-to-end tests
pytest -m "security"         # Security tests
pytest -m "slow"             # Slow tests
```

## Coverage

```bash
# Generate HTML report
pytest --cov=app --cov-report=html

# View report
start htmlcov/index.html
```

## Load Testing

```bash
# Start server first
python -m uvicorn app.main:app --reload

# Run Locust (in another terminal)
locust -f tests/load/locustfile.py --host http://localhost:8000
```

## CI/CD Pipeline

The pipeline runs on every push/PR:

| Stage | Tools | Purpose |
|-------|-------|---------|
| Lint | Black, isort, Flake8 | Code quality |
| Security | Bandit, Safety | Vulnerability scan |
| Unit Tests | pytest | Business logic |
| Integration | pytest + Redis | Service integration |
| E2E | pytest | Full flows |
| Security Tests | pytest | Attack vectors |
| Coverage | pytest-cov | 70% minimum |
| Docker | Buildx | Image builds |
| OWASP ZAP | ZAP Action | Dynamic scan (nightly) |

## Environments

| File | Purpose |
|------|---------|
| `.env` | Local development |
| `.env.staging` | Staging deployment |
| `.env.prod` | Production deployment |

## Staging Deployment

```bash
docker-compose -f docker-compose.staging.yml up -d
```
