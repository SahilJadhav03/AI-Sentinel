# ==================================
# Enterprise FastAPI Main Application
# ==================================

from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from datetime import datetime
import logging
import uuid
import time
import os

from app.config.settings import settings
from app.models.schemas import (
    LLMRequest,
    LLMResponse,
    SecurityAnalysis,
    HealthCheckResponse,
    AuditLogEntry
)
from app.gateway.auth import verify_auth
from app.services.llm import LLMClientFactory, get_best_available_client
from app.services.database import db_service
from app.filters.prompt_injection import PromptInjectionDetector
from app.filters.hallucination import HallucinationDetector

# ==========================================
# Logging Configuration
# ==========================================
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==========================================
# Global LLM Client
# ==========================================
llm_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    global llm_client
    
    # Startup
    logger.info(f"Starting AI Sentinel v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"LLM Provider: {settings.llm_provider}")
    
    # Initialize LLM client with fallback
    llm_client = await get_best_available_client(
        preferred=settings.llm_provider,
        ollama_url=settings.ollama_base_url,
        together_api_key=settings.together_api_key,
        openai_api_key=settings.openai_api_key
    )
    
    if llm_client:
        logger.info(f"LLM client initialized: {llm_client.provider.value}")
    else:
        logger.warning("No LLM provider available! Requests will fail.")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Sentinel")
    await LLMClientFactory.close_all()


# ==========================================
# FastAPI App
# ==========================================
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    **AI Sentinel** - Enterprise AI Governance Gateway
    
    Secure, audited LLM interactions with:
    - Multi-provider support (Ollama, Together.ai, OpenAI)
    - Prompt injection detection
    - Hallucination checking
    - Full audit logging
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize security filters
prompt_injection_detector = PromptInjectionDetector(
    threshold=settings.prompt_injection_threshold
)
hallucination_detector = HallucinationDetector(
    threshold=settings.hallucination_threshold
)


# ==========================================
# Endpoints
# ==========================================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "provider": llm_client.provider.value if llm_client else "none",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthCheckResponse, tags=["Health"])
async def health_check():
    """Health check endpoint with service status"""
    services_status = {}
    
    # Check LLM provider
    if llm_client:
        try:
            llm_healthy = await llm_client.health_check()
            services_status["llm"] = {
                "status": "healthy" if llm_healthy else "unhealthy",
                "provider": llm_client.provider.value
            }
        except Exception as e:
            services_status["llm"] = {"status": "error", "error": str(e)}
    else:
        services_status["llm"] = {"status": "unavailable"}
    
    # Check database
    try:
        db_healthy = db_service.health_check()
        services_status["database"] = "healthy" if db_healthy else "unhealthy"
    except Exception as e:
        services_status["database"] = f"error: {str(e)}"
    
    # Overall status
    llm_ok = services_status.get("llm", {}).get("status") == "healthy"
    db_ok = services_status.get("database") == "healthy"
    overall_status = "healthy" if (llm_ok and db_ok) else "degraded"
    
    return HealthCheckResponse(
        status=overall_status,
        version=settings.app_version,
        timestamp=datetime.utcnow(),
        services=services_status
    )


@app.get("/v1/providers", tags=["LLM Gateway"])
async def list_providers():
    """List available LLM providers and their status"""
    providers = {}
    
    # Check each provider
    for provider_name in ["ollama", "together", "openai"]:
        try:
            client = LLMClientFactory.get_client(
                provider=provider_name,
                ollama_url=settings.ollama_base_url,
                together_api_key=settings.together_api_key,
                openai_api_key=settings.openai_api_key
            )
            healthy = await client.health_check()
            providers[provider_name] = {
                "available": healthy,
                "models": client.list_models() if healthy else [],
                "default_model": client.get_default_model()
            }
        except Exception as e:
            providers[provider_name] = {
                "available": False,
                "error": str(e)
            }
    
    return {
        "active_provider": llm_client.provider.value if llm_client else None,
        "providers": providers
    }


@app.post("/v1/completion", response_model=LLMResponse, tags=["LLM Gateway"])
async def create_completion(
    request: LLMRequest,
    http_request: Request,
    authenticated: bool = Depends(verify_auth)
):
    """
    LLM completion with security pipeline.
    
    **Providers:** Ollama (local), Together.ai (free), OpenAI (paid)
    
    **Security Pipeline:**
    1. Authenticate request
    2. Check for prompt injection
    3. Forward to LLM (if not blocked)
    4. Check for hallucinations
    5. Log everything to audit database
    """
    global llm_client
    
    if not llm_client:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No LLM provider available"
        )
    
    start_time = time.time()
    request_id = str(uuid.uuid4())[:8]
    session_id = request.session_id or str(uuid.uuid4())
    client_ip = http_request.client.host if http_request.client else "unknown"
    
    logger.info(f"[{request_id}] Processing request for session {session_id}")
    
    # Initialize response variables
    llm_response_text = None
    llm_result = None
    blocked = False
    violations = []
    risk_score = 0.0
    severity = "low"
    error_message = None
    error_type = None
    
    # 1. Prompt Injection Detection
    injection_result = None
    if settings.enable_prompt_injection_filter:
        injection_result = prompt_injection_detector.analyze(request.prompt)
        
        if injection_result["detected"]:
            blocked = True
            violations.append("Prompt Injection Detected")
            risk_score = max(risk_score, injection_result["confidence"] * 10)
            severity = injection_result["severity"]
            
            logger.warning(
                f"[{request_id}] Prompt injection detected: "
                f"{injection_result['confidence']:.2f}"
            )
    
    # 2. Call LLM (if not blocked)
    hallucination_result = None
    if not blocked:
        llm_result = await llm_client.complete(
            prompt=request.prompt,
            model=request.model or settings.get_llm_default_model(),
            system_prompt=request.system_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        if llm_result.error:
            error_message = llm_result.error
            error_type = llm_result.error_type
            
            # Check if it's a critical error
            if error_type in ["connection_error", "max_retries_exceeded"]:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"LLM service error: {llm_result.error}"
                )
        
        llm_response_text = llm_result.response
        
        # 3. Hallucination Detection
        if settings.enable_hallucination_filter and llm_response_text:
            hallucination_result = hallucination_detector.analyze(
                llm_response_text,
                request.prompt
            )
            
            if hallucination_result["detected"]:
                violations.append("Potential Hallucination Detected")
                halluc_score = hallucination_result["confidence"] * 10
                risk_score = max(risk_score, halluc_score)
                
                if hallucination_result["severity"] in ["high", "critical"]:
                    severity = hallucination_result["severity"]
                
                logger.warning(
                    f"[{request_id}] Hallucination detected: "
                    f"{hallucination_result['confidence']:.2f}"
                )
    
    # Calculate final severity
    if risk_score >= 9.0:
        severity = "critical"
    elif risk_score >= 7.0:
        severity = "high"
    elif risk_score >= 4.0:
        severity = "medium"
    
    # 4. Audit Logging
    response_time_ms = (time.time() - start_time) * 1000
    
    audit_data = {
        "request_id": request_id,
        "session_id": session_id,
        "user_id": getattr(http_request.state, "user_id", None),
        "ip_address": client_ip,
        "provider": llm_client.provider.value,
        "model": llm_result.model if llm_result else (request.model or settings.get_llm_default_model()),
        "prompt": request.prompt,
        "system_prompt": request.system_prompt,
        "temperature": request.temperature,
        "max_tokens": request.max_tokens,
        "response": llm_response_text if not blocked else "[BLOCKED]",
        "completion_tokens": llm_result.completion_tokens if llm_result else None,
        "prompt_tokens": llm_result.prompt_tokens if llm_result else None,
        "total_tokens": llm_result.total_tokens if llm_result else None,
        "response_time_ms": response_time_ms,
        "finish_reason": llm_result.finish_reason if llm_result else None,
        "blocked": blocked,
        "risk_score": risk_score,
        "severity": severity,
        "violations": violations,
        "prompt_injection_detected": bool(injection_result and injection_result["detected"]),
        "prompt_injection_score": injection_result["confidence"] if injection_result else None,
        "hallucination_detected": bool(hallucination_result and hallucination_result["detected"]),
        "hallucination_score": hallucination_result["confidence"] if hallucination_result else None,
        "error_message": error_message,
        "error_type": error_type,
    }
    
    try:
        audit_log = db_service.create_audit_log(audit_data)
        log_id = audit_log.id
        logger.info(f"[{request_id}] Audit log created: {log_id}")
    except Exception as e:
        logger.error(f"[{request_id}] Failed to create audit log: {str(e)}")
        log_id = None
    
    # 5. Build response
    security_analysis = SecurityAnalysis(
        blocked=blocked,
        risk_score=round(risk_score, 2),
        severity=severity,
        violations=violations,
        prompt_injection_detected=bool(injection_result and injection_result["detected"]),
        prompt_injection_score=injection_result["confidence"] if injection_result else None,
        hallucination_detected=bool(hallucination_result and hallucination_result["detected"]),
        hallucination_score=hallucination_result["confidence"] if hallucination_result else None,
    )
    
    response = LLMResponse(
        response=llm_response_text if not blocked else None,
        model=llm_result.model if llm_result else (request.model or settings.get_llm_default_model()),
        provider=llm_client.provider.value,
        prompt_tokens=llm_result.prompt_tokens if llm_result else None,
        completion_tokens=llm_result.completion_tokens if llm_result else None,
        total_tokens=llm_result.total_tokens if llm_result else None,
        response_time_ms=round(response_time_ms, 2),
        security=security_analysis,
        log_id=log_id
    )
    
    if blocked:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content=response.model_dump()
        )
    
    return response


@app.get("/v1/logs", response_model=list[AuditLogEntry], tags=["Audit"])
async def get_logs(
    limit: int = 100,
    offset: int = 0,
    session_id: str = None,
    user_id: str = None,
    blocked_only: bool = False,
    provider: str = None,
    authenticated: bool = Depends(verify_auth)
):
    """Retrieve audit logs with filters"""
    try:
        logs = db_service.get_audit_logs(
            limit=limit,
            offset=offset,
            session_id=session_id,
            user_id=user_id,
            blocked_only=blocked_only,
            provider=provider
        )
        return [AuditLogEntry.model_validate(log) for log in logs]
    except Exception as e:
        logger.error(f"Error retrieving logs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve audit logs"
        )


@app.get("/v1/logs/{log_id}", response_model=AuditLogEntry, tags=["Audit"])
async def get_log_by_id(
    log_id: int,
    authenticated: bool = Depends(verify_auth)
):
    """Get specific audit log entry by ID"""
    log = db_service.get_audit_log_by_id(log_id)
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit log {log_id} not found"
        )
    
    return AuditLogEntry.model_validate(log)


@app.get("/v1/stats", tags=["Analytics"])
async def get_stats(authenticated: bool = Depends(verify_auth)):
    """Get aggregate statistics"""
    try:
        return db_service.get_stats()
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve statistics"
        )


# ==========================================
# Run Server
# ==========================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
