# ==================================
# LLM Base Client - Abstract Interface
# ==================================

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import asyncio
import time
import logging

logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    """Supported LLM providers"""
    TOGETHER = "together"
    OLLAMA = "ollama"
    OPENAI = "openai"  # Optional paid


@dataclass
class LLMResponse:
    """Standardized LLM response"""
    response: Optional[str]
    model: str
    provider: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    response_time_ms: float = 0.0
    finish_reason: Optional[str] = None
    error: Optional[str] = None
    error_type: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "response": self.response,
            "model": self.model,
            "provider": self.provider,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "response_time_ms": self.response_time_ms,
            "finish_reason": self.finish_reason,
            "error": self.error,
            "error_type": self.error_type
        }


class BaseLLMClient(ABC):
    """
    Abstract base class for all LLM providers.
    Implements common functionality: retry logic, timeout, metrics.
    """
    
    provider: LLMProvider = None
    
    def __init__(
        self,
        timeout: int = 60,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ):
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    @abstractmethod
    async def _call_api(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> LLMResponse:
        """Provider-specific API call - must be implemented"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if provider is available"""
        pass
    
    @abstractmethod
    def get_default_model(self) -> str:
        """Return default model for this provider"""
        pass
    
    @abstractmethod
    def list_models(self) -> List[str]:
        """List available models"""
        pass
    
    async def complete(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
        **kwargs
    ) -> LLMResponse:
        """
        Generate completion with retry logic and timeout.
        
        Args:
            prompt: User prompt
            model: Model name (uses default if not specified)
            system_prompt: System context
            temperature: Sampling temperature (0.0 - 2.0)
            max_tokens: Maximum tokens to generate
            **kwargs: Provider-specific parameters
            
        Returns:
            LLMResponse with result or error
        """
        start_time = time.time()
        model = model or self.get_default_model()
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Retry loop
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.info(f"[{self.provider.value}] Request to {model} (attempt {attempt + 1})")
                
                # Call with timeout
                response = await asyncio.wait_for(
                    self._call_api(
                        messages=messages,
                        model=model,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        **kwargs
                    ),
                    timeout=self.timeout
                )
                
                # Success
                response.response_time_ms = (time.time() - start_time) * 1000
                logger.info(
                    f"[{self.provider.value}] Completed: "
                    f"{response.total_tokens or 'N/A'} tokens in {response.response_time_ms:.0f}ms"
                )
                return response
                
            except asyncio.TimeoutError:
                last_error = f"Timeout after {self.timeout}s"
                logger.warning(f"[{self.provider.value}] {last_error}")
                
            except Exception as e:
                last_error = str(e)
                logger.warning(f"[{self.provider.value}] Error: {last_error}")
            
            # Wait before retry (exponential backoff)
            if attempt < self.max_retries - 1:
                delay = self.retry_delay * (2 ** attempt)
                logger.info(f"[{self.provider.value}] Retrying in {delay:.1f}s...")
                await asyncio.sleep(delay)
        
        # All retries failed
        return LLMResponse(
            response=None,
            model=model,
            provider=self.provider.value,
            response_time_ms=(time.time() - start_time) * 1000,
            error=last_error,
            error_type="max_retries_exceeded"
        )
