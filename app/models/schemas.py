# ==================================
# Enterprise Pydantic Schemas
# ==================================

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class LLMRequest(BaseModel):
    """Request schema for LLM completion"""
    prompt: str = Field(..., description="User prompt to send to LLM", min_length=1)
    model: Optional[str] = Field(None, description="Model to use (provider-specific)")
    system_prompt: Optional[str] = Field(None, description="System prompt for context")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(1000, ge=1, le=4000, description="Maximum tokens to generate")
    session_id: Optional[str] = Field(None, description="Session identifier for tracking")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "What are the security risks of prompt injection?",
                "model": "llama3",
                "temperature": 0.7,
                "max_tokens": 500
            }
        }


class SecurityAnalysis(BaseModel):
    """Security filter analysis results"""
    blocked: bool = Field(..., description="Whether request was blocked")
    risk_score: float = Field(..., ge=0.0, le=10.0, description="Overall risk score (0-10)")
    severity: str = Field(..., description="Severity level: low, medium, high, critical")
    violations: List[str] = Field(default_factory=list, description="List of security violations")
    prompt_injection_detected: bool = False
    prompt_injection_score: Optional[float] = None
    hallucination_detected: bool = False
    hallucination_score: Optional[float] = None


class LLMResponse(BaseModel):
    """Response schema for LLM completion"""
    response: Optional[str] = Field(None, description="Generated response from LLM")
    model: str = Field(..., description="Model used for generation")
    provider: Optional[str] = Field(None, description="LLM provider (ollama, together, openai)")
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    response_time_ms: Optional[float] = None
    
    # Security analysis
    security: SecurityAnalysis
    
    # Audit
    log_id: Optional[int] = Field(None, description="Audit log entry ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "Prompt injection is a security vulnerability...",
                "model": "llama3",
                "provider": "ollama",
                "total_tokens": 245,
                "response_time_ms": 1250.5,
                "security": {
                    "blocked": False,
                    "risk_score": 0.2,
                    "severity": "low",
                    "violations": []
                },
                "log_id": 123
            }
        }


class AuditLogEntry(BaseModel):
    """Audit log entry schema"""
    id: int
    created_at: Optional[datetime] = None
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    provider: Optional[str] = None
    model: str
    prompt: str
    response: Optional[str] = None
    blocked: bool = False
    risk_score: float = 0.0
    severity: Optional[str] = None
    violations: Optional[List[str]] = None
    prompt_injection_detected: bool = False
    prompt_injection_score: Optional[float] = None
    hallucination_detected: bool = False
    hallucination_score: Optional[float] = None
    total_tokens: Optional[int] = None
    response_time_ms: Optional[float] = None
    error_message: Optional[str] = None
    error_type: Optional[str] = None
    
    class Config:
        from_attributes = True


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = "healthy"
    version: str
    timestamp: datetime
    services: Dict[str, Any] = Field(default_factory=dict)


class ProviderInfo(BaseModel):
    """LLM provider information"""
    available: bool
    models: List[str] = []
    default_model: Optional[str] = None
    error: Optional[str] = None


class ProvidersResponse(BaseModel):
    """Response for /v1/providers endpoint"""
    active_provider: Optional[str] = None
    providers: Dict[str, ProviderInfo] = {}


class StatsResponse(BaseModel):
    """Aggregate statistics response"""
    total_requests: int
    blocked_requests: int
    block_rate: float
    avg_risk_score: float
    avg_response_time_ms: float
    by_provider: Dict[str, int] = {}


class TokenData(BaseModel):
    """JWT token data"""
    username: Optional[str] = None
    scopes: List[str] = []


class Token(BaseModel):
    """Access token response"""
    access_token: str
    token_type: str = "bearer"
