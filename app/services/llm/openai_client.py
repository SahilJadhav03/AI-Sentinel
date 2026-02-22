# ==================================
# OpenAI LLM Client (Optional Paid)
# ==================================

from openai import AsyncOpenAI, OpenAIError
from typing import Dict, Any, List, Optional
import logging

from app.services.llm.base import BaseLLMClient, LLMResponse, LLMProvider

logger = logging.getLogger(__name__)


class OpenAIClient(BaseLLMClient):
    """
    OpenAI client for GPT models.
    
    This is an optional paid provider.
    Works with standard OpenAI API or compatible endpoints.
    """
    
    provider = LLMProvider.OPENAI
    
    MODELS = [
        "gpt-3.5-turbo",
        "gpt-4",
        "gpt-4-turbo-preview",
        "gpt-4o",
        "gpt-4o-mini",
    ]
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 60,
        max_retries: int = 3
    ):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout
        )
    
    def get_default_model(self) -> str:
        return "gpt-3.5-turbo"
    
    def list_models(self) -> List[str]:
        return self.MODELS
    
    async def _call_api(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> LLMResponse:
        """Make API call to OpenAI"""
        
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            choice = response.choices[0]
            usage = response.usage
            
            return LLMResponse(
                response=choice.message.content,
                model=response.model,
                provider=self.provider.value,
                prompt_tokens=usage.prompt_tokens if usage else None,
                completion_tokens=usage.completion_tokens if usage else None,
                total_tokens=usage.total_tokens if usage else None,
                finish_reason=choice.finish_reason
            )
            
        except OpenAIError as e:
            logger.error(f"[OpenAI] API error: {str(e)}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=str(e),
                error_type="api_error"
            )
            
        except Exception as e:
            logger.error(f"[OpenAI] Error: {str(e)}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=str(e),
                error_type="unknown"
            )
    
    async def health_check(self) -> bool:
        """Check if OpenAI API is accessible"""
        try:
            await self.client.models.list()
            return True
        except Exception as e:
            logger.warning(f"[OpenAI] Health check failed: {e}")
            return False
