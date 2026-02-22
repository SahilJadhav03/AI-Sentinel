# ==================================
# Together.ai LLM Client (Free Tier)
# ==================================

import httpx
from typing import Dict, Any, List, Optional
import logging

from app.services.llm.base import BaseLLMClient, LLMResponse, LLMProvider

logger = logging.getLogger(__name__)


class TogetherClient(BaseLLMClient):
    """
    Together.ai client for free/low-cost LLM access.
    
    Free tier includes:
    - Llama 2/3 models
    - Mistral models
    - Many open-source models
    
    API Docs: https://docs.together.ai/
    """
    
    provider = LLMProvider.TOGETHER
    BASE_URL = "https://api.together.xyz/v1"
    
    # Popular free models on Together.ai
    MODELS = [
        "meta-llama/Llama-3-8b-chat-hf",
        "meta-llama/Llama-3-70b-chat-hf",
        "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "mistralai/Mistral-7B-Instruct-v0.2",
        "togethercomputer/RedPajama-INCITE-7B-Chat",
        "Qwen/Qwen1.5-72B-Chat",
    ]
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        timeout: int = 60,
        max_retries: int = 3
    ):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=timeout,
            headers={"Authorization": f"Bearer {api_key}"} if api_key else {}
        )
    
    def get_default_model(self) -> str:
        return "meta-llama/Llama-3-8b-chat-hf"
    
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
        """Make API call to Together.ai"""
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        try:
            response = await self.client.post(
                "/chat/completions",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            # Parse response
            choice = data["choices"][0]
            usage = data.get("usage", {})
            
            return LLMResponse(
                response=choice["message"]["content"],
                model=data.get("model", model),
                provider=self.provider.value,
                prompt_tokens=usage.get("prompt_tokens"),
                completion_tokens=usage.get("completion_tokens"),
                total_tokens=usage.get("total_tokens"),
                finish_reason=choice.get("finish_reason")
            )
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
            logger.error(f"[Together] API error: {error_msg}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=error_msg,
                error_type="api_error"
            )
            
        except Exception as e:
            logger.error(f"[Together] Error: {str(e)}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=str(e),
                error_type="unknown"
            )
    
    async def health_check(self) -> bool:
        """Check if Together.ai is accessible"""
        try:
            response = await self.client.get("/models")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"[Together] Health check failed: {e}")
            return False
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()
