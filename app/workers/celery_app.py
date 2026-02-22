# ==================================
# Celery Application Configuration
# ==================================

from celery import Celery
import os

# Get Redis URL from environment
redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

# Create Celery app
celery_app = Celery(
    "ai_sentinel",
    broker=redis_url,
    backend=redis_url,
    include=["app.workers.tasks"]
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Task execution
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    
    # Rate limiting
    task_default_rate_limit="100/m",
    
    # Result backend
    result_expires=3600,  # 1 hour
    
    # Worker settings
    worker_prefetch_multiplier=4,
    worker_concurrency=4,
)

# Task routing
celery_app.conf.task_routes = {
    "app.workers.tasks.log_to_database": {"queue": "logging"},
    "app.workers.tasks.recheck_hallucination": {"queue": "analysis"},
    "app.workers.tasks.compute_risk_metrics": {"queue": "analytics"},
}
