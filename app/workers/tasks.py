# ==================================
# Celery Background Tasks
# ==================================

from app.workers.celery_app import celery_app
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=3)
def log_to_database(self, audit_data: Dict[str, Any]) -> int:
    """
    Async logging to database.
    Used for non-blocking audit log creation.
    
    Args:
        audit_data: Audit log data dictionary
        
    Returns:
        Created log ID
    """
    try:
        from app.services.database import db_service
        
        audit_log = db_service.create_audit_log(audit_data)
        logger.info(f"Async audit log created: {audit_log.id}")
        return audit_log.id
        
    except Exception as e:
        logger.error(f"Failed to create async audit log: {e}")
        self.retry(exc=e, countdown=5)


@celery_app.task(bind=True, max_retries=2)
def recheck_hallucination(self, log_id: int, response_text: str, prompt: str) -> Dict:
    """
    Deferred hallucination re-check.
    Can use more thorough analysis than real-time check.
    
    Args:
        log_id: Audit log ID to update
        response_text: LLM response to analyze
        prompt: Original prompt for context
        
    Returns:
        Analysis results
    """
    try:
        from app.filters.hallucination import HallucinationDetector
        from app.services.database import db_service
        
        # Use lower threshold for deeper analysis
        detector = HallucinationDetector(threshold=0.5)
        result = detector.analyze(response_text, prompt)
        
        # Update log if needed
        if result["detected"]:
            logger.info(f"Deferred hallucination detected for log {log_id}")
            # Could update DB here with new analysis
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to recheck hallucination: {e}")
        self.retry(exc=e, countdown=10)


@celery_app.task
def compute_risk_metrics() -> Dict:
    """
    Compute aggregate risk metrics for dashboard.
    Scheduled task for analytics.
    
    Returns:
        Computed metrics
    """
    try:
        from app.services.database import db_service
        
        stats = db_service.get_stats()
        logger.info(f"Computed risk metrics: {stats['total_requests']} requests")
        
        return stats
        
    except Exception as e:
        logger.error(f"Failed to compute metrics: {e}")
        return {}


@celery_app.task
def cleanup_old_logs(days: int = 90) -> int:
    """
    Clean up old audit logs.
    Retention policy enforcement.
    
    Args:
        days: Logs older than this will be deleted
        
    Returns:
        Number of deleted logs
    """
    try:
        from app.services.database import db_service
        from datetime import datetime, timedelta
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        # Implementation would delete logs older than cutoff
        logger.info(f"Cleanup task: would delete logs before {cutoff}")
        return 0
        
    except Exception as e:
        logger.error(f"Failed to cleanup logs: {e}")
        return 0


# Periodic tasks (celery beat)
celery_app.conf.beat_schedule = {
    "compute-metrics-hourly": {
        "task": "app.workers.tasks.compute_risk_metrics",
        "schedule": 3600.0,  # Every hour
    },
    "cleanup-logs-daily": {
        "task": "app.workers.tasks.cleanup_old_logs",
        "schedule": 86400.0,  # Every day
        "args": (90,),  # 90 days retention
    },
}
