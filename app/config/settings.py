# ==================================
# Enterprise Configuration Management
# ==================================

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional, List
from enum import Enum


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"


class Settings(BaseSettings):
    """
    Enterprise application settings.
    Loaded from environment variables with multi-provider support.
    """

    # ==========================================
    # Application
    # ==========================================
    app_name: str = "AI Sentinel"
    app_version: str = "2.0.0"
    environment: str = Field(
        default="development",
        description="Environment: development, staging, production, testing"
    )
    debug: bool = False
    
    # ==========================================
    # LLM Provider Configuration
    # ==========================================
    # Primary provider: ollama, together, openai
    llm_provider: str = Field(
        default="ollama",
        description="Primary LLM provider"
    )
    
    # Ollama (Local - Free)
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama server URL"
    )
    ollama_default_model: str = "llama3"
    
    # Together.ai (Cloud - Free tier available)
    together_api_key: Optional[str] = Field(
        default=None,
        description="Together.ai API key (optional)"
    )
    together_default_model: str = "meta-llama/Llama-3-8b-chat-hf"
    
    # OpenAI (Cloud - Paid)
    openai_api_key: Optional[str] = Field(
        default=None,
        description="OpenAI API key (optional)"
    )
    openai_default_model: str = "gpt-3.5-turbo"
    
    # ==========================================
    # LLM Parameters
    # ==========================================
    default_model: Optional[str] = None  # Uses provider default if not set
    max_tokens: int = 1000
    temperature: float = 0.7
    request_timeout: int = 60
    max_retries: int = 3
    
    # ==========================================
    # Authentication
    # ==========================================
    api_secret_key: str = Field(
        default="development-secret-key-change-in-production",
        description="Secret key for JWT encoding"
    )
    api_key: Optional[str] = Field(
        default=None,
        description="API key for gateway access"
    )
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # ==========================================
    # Database
    # ==========================================
    database_url: str = Field(
        default="sqlite:///./audit_logs.db",
        description="Database connection URL"
    )
    # For async PostgreSQL: postgresql+asyncpg://user:pass@host/db
    database_pool_size: int = 20
    database_max_overflow: int = 10
    
    # ==========================================
    # Redis (for rate limiting, caching, Celery)
    # ==========================================
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL"
    )
    
    # ==========================================
    # Rate Limiting
    # ==========================================
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds
    
    # ==========================================
    # Security Filters
    # ==========================================
    enable_prompt_injection_filter: bool = True
    enable_hallucination_filter: bool = True
    prompt_injection_threshold: float = 0.7
    hallucination_threshold: float = 0.6
    
    # ==========================================
    # Observability
    # ==========================================
    log_level: str = "INFO"
    log_format: str = "json"  # json or text
    enable_metrics: bool = True
    metrics_port: int = 9090
    otlp_endpoint: Optional[str] = None  # OpenTelemetry endpoint
    
    # ==========================================
    # CORS
    # ==========================================
    cors_origins: List[str] = Field(
        default=["*"],
        description="Allowed CORS origins"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Support Docker secrets
        secrets_dir = "/run/secrets"
    
    def get_llm_default_model(self) -> str:
        """Get default model for configured provider"""
        if self.default_model:
            return self.default_model
        
        if self.llm_provider == "ollama":
            return self.ollama_default_model
        elif self.llm_provider == "together":
            return self.together_default_model
        elif self.llm_provider == "openai":
            return self.openai_default_model
        
        return "llama3"


# Global settings instance
settings = Settings()
