# ==================================
# OpenAI LLM Service
# ==================================

import asyncio
import time
from typing import Optional, Dict, Any
from openai import AsyncOpenAI, OpenAIError
import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)


class LLMService:
    """
    Service for interacting with OpenAI API.
    Handles request/response, error handling, and metrics.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Args:
            api_key: OpenAI API key (defaults to settings)
        """
        self.api_key = api_key or settings.openai_api_key
        self.client = AsyncOpenAI(api_key=self.api_key)
        self.default_model = settings.default_model
        self.max_tokens = settings.max_tokens
        self.temperature = settings.temperature
        self.timeout = settings.request_timeout
    
    async def complete(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        generate completion from OpenAI.
        
        Args:
            prompt: User prompt
            model: Model name (defaults to settings)
            system_prompt: System context
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            **kwargs: Additional OpenAI parameters
            
        Returns:
            Dictionary with response and metadata
        """
        start_time = time.time()
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Parameters
        model = model or self.default_model
        temperature = temperature if temperature is not None else self.temperature
        max_tokens = max_tokens or self.max_tokens
        
        try:
            logger.info(f"Sending request to {model}")
            
            # Make API call
            response = await asyncio.wait_for(
                self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs
                ),
                timeout=self.timeout
            )
            
            # Extract data
            response_text = response.choices[0].message.content
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            
            response_time = (time.time() - start_time) * 1000  # milliseconds
            
            logger.info(
                f"Completed request: {total_tokens} tokens in {response_time:.2f}ms"
            )
            
            return {
                "response": response_text,
                "model": model,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
                "response_time_ms": response_time,
                "finish_reason": response.choices[0].finish_reason,
                "error": None
            }
            
        except asyncio.TimeoutError:
            error_msg = f"Request timeout after {self.timeout}s"
            logger.error(error_msg)
            return {
                "response": None,
                "model": model,
                "error": error_msg,
                "error_type": "timeout"
            }
            
        except OpenAIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return {
                "response": None,
                "model": model,
                "error": str(e),
                "error_type": "api_error"
            }
            
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {
                "response": None,
                "model": model,
                "error": str(e),
                "error_type": "unknown"
            }
    
    async def health_check(self) -> bool:
        """
        Check if OpenAI API is accessible.
        
        Returns:
            True if API is healthy
        """
        try:
            response = await asyncio.wait_for(
                self.client.models.list(),
                timeout=5.0
            )
            return bool(response)
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False
