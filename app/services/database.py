# ==================================
# Async Database Service
# ==================================

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool, QueuePool
from contextlib import contextmanager, asynccontextmanager
from typing import Optional, List, Dict, Any
import logging

from app.models.audit_log import Base, AuditLog
from app.config.settings import settings

logger = logging.getLogger(__name__)


class DatabaseService:
    """
    Enhanced database service with connection pooling.
    Supports SQLite (sync) and PostgreSQL (with pooling).
    """
    
    def __init__(self, database_url: str = None):
        self.database_url = database_url or settings.database_url
        self._setup_engine()
        self.create_tables()
    
    def _setup_engine(self):
        """Configure engine based on database type"""
        if "sqlite" in self.database_url:
            # SQLite: use StaticPool for thread safety
            self.engine = create_engine(
                self.database_url,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool
            )
        else:
            # PostgreSQL: use connection pooling
            self.engine = create_engine(
                self.database_url,
                poolclass=QueuePool,
                pool_size=settings.database_pool_size,
                max_overflow=settings.database_max_overflow,
                pool_pre_ping=True,  # Check connections before use
                pool_recycle=3600,   # Recycle connections after 1 hour
            )
        
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
    
    def create_tables(self):
        """Create all database tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created/verified")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    @contextmanager
    def get_session(self) -> Session:
        """Context manager for database sessions"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Database error: {str(e)}")
            raise
        finally:
            session.close()
    
    def health_check(self) -> bool:
        """Check database connectivity"""
        try:
            with self.get_session() as session:
                session.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    # ==========================================
    # Audit Log Operations
    # ==========================================
    
    def create_audit_log(self, log_data: dict) -> AuditLog:
        """Create new audit log entry"""
        # Remove 'metadata' if present to avoid SQLAlchemy conflict
        if 'metadata' in log_data:
            log_data['extra_metadata'] = log_data.pop('metadata')
        
        with self.get_session() as session:
            audit_log = AuditLog(**log_data)
            session.add(audit_log)
            session.flush()
            session.refresh(audit_log)
            
            # Detach from session for return
            log_id = audit_log.id
            log_dict = audit_log.to_dict()
            
        # Return a simple object with the ID
        class AuditLogResult:
            def __init__(self, id, data):
                self.id = id
                self._data = data
            def to_dict(self):
                return self._data
        
        return AuditLogResult(log_id, log_dict)
    
    def get_audit_logs(
        self,
        limit: int = 100,
        offset: int = 0,
        session_id: str = None,
        user_id: str = None,
        blocked_only: bool = False,
        severity: str = None,
        provider: str = None
    ) -> List[Dict[str, Any]]:
        """Retrieve audit logs with filters"""
        with self.get_session() as session:
            query = session.query(AuditLog)
            
            if session_id:
                query = query.filter(AuditLog.session_id == session_id)
            if user_id:
                query = query.filter(AuditLog.user_id == user_id)
            if blocked_only:
                query = query.filter(AuditLog.blocked == True)
            if severity:
                query = query.filter(AuditLog.severity == severity)
            if provider:
                query = query.filter(AuditLog.provider == provider)
            
            logs = query.order_by(
                AuditLog.created_at.desc()
            ).limit(limit).offset(offset).all()
            
            return [log.to_dict() for log in logs]
    
    def get_audit_log_by_id(self, log_id: int) -> Optional[Dict[str, Any]]:
        """Get single audit log by ID"""
        with self.get_session() as session:
            log = session.query(AuditLog).filter(AuditLog.id == log_id).first()
            return log.to_dict() if log else None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get aggregate statistics"""
        with self.get_session() as session:
            from sqlalchemy import func
            
            total = session.query(func.count(AuditLog.id)).scalar() or 0
            blocked = session.query(func.count(AuditLog.id)).filter(
                AuditLog.blocked == True
            ).scalar() or 0
            avg_risk = session.query(func.avg(AuditLog.risk_score)).scalar() or 0.0
            avg_response_time = session.query(
                func.avg(AuditLog.response_time_ms)
            ).scalar() or 0.0
            
            # By provider
            provider_counts = session.query(
                AuditLog.provider,
                func.count(AuditLog.id)
            ).group_by(AuditLog.provider).all()
            
            return {
                "total_requests": total,
                "blocked_requests": blocked,
                "block_rate": (blocked / total * 100) if total > 0 else 0,
                "avg_risk_score": round(avg_risk, 2),
                "avg_response_time_ms": round(avg_response_time, 2),
                "by_provider": {p: c for p, c in provider_counts if p}
            }


# Global database instance
db_service = DatabaseService()
