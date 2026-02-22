# ==================================
# Database Models (Fixed for SQLAlchemy)
# ==================================

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, JSON
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class AuditLog(Base):
    """
    Audit log entry for all LLM interactions.
    Immutable record for compliance and forensic analysis.
    """
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    # Request Metadata
    session_id = Column(String(64), index=True)
    user_id = Column(String(128), index=True)
    ip_address = Column(String(45))
    request_id = Column(String(64), index=True)  # For tracing
    
    # LLM Provider Info
    provider = Column(String(32), index=True)  # ollama, together, openai
    model = Column(String(128), nullable=False)
    
    # Request
    prompt = Column(Text, nullable=False)
    system_prompt = Column(Text)
    temperature = Column(Float)
    max_tokens = Column(Integer)
    
    # Response
    response = Column(Text)
    completion_tokens = Column(Integer)
    prompt_tokens = Column(Integer)
    total_tokens = Column(Integer)
    response_time_ms = Column(Float)
    finish_reason = Column(String(32))
    
    # Security Analysis
    blocked = Column(Boolean, default=False, index=True)
    risk_score = Column(Float, default=0.0, index=True)
    severity = Column(String(32), index=True)  # low, medium, high, critical
    violations = Column(JSON)  # List of rule violations
    
    # Filter Results
    prompt_injection_detected = Column(Boolean, default=False)
    prompt_injection_score = Column(Float)
    hallucination_detected = Column(Boolean, default=False)
    hallucination_score = Column(Float)
    
    # Error tracking
    error_message = Column(Text)
    error_type = Column(String(64))
    
    # Additional Metadata (renamed to avoid SQLAlchemy conflict)
    extra_metadata = Column(JSON)
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, provider={self.provider}, session={self.session_id}, blocked={self.blocked})>"
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "request_id": self.request_id,
            "provider": self.provider,
            "model": self.model,
            "prompt": self.prompt,
            "response": self.response,
            "blocked": self.blocked,
            "risk_score": self.risk_score,
            "severity": self.severity,
            "violations": self.violations,
            "prompt_injection_detected": self.prompt_injection_detected,
            "prompt_injection_score": self.prompt_injection_score,
            "hallucination_detected": self.hallucination_detected,
            "hallucination_score": self.hallucination_score,
            "total_tokens": self.total_tokens,
            "response_time_ms": self.response_time_ms,
            "error_message": self.error_message,
            "error_type": self.error_type
        }
