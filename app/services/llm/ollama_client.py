# ==================================
# Ollama LLM Client (Local/Self-Hosted)
# ==================================

import httpx
from typing import Dict, Any, List, Optional
import logging

from app.services.llm.base import BaseLLMClient, LLMResponse, LLMProvider

logger = logging.getLogger(__name__)


class OllamaClient(BaseLLMClient):
    """
    Ollama client for local/self-hosted LLMs.
    
    Ollama runs models locally with no API costs.
    Install: https://ollama.ai/
    
    Default endpoint: http://localhost:11434
    """
    
    provider = LLMProvider.OLLAMA
    
    # Popular Ollama models
    MODELS = [
        "llama3",
        "llama3:8b",
        "llama3:70b",
        "mistral",
        "mistral:7b",
        "mixtral",
        "codellama",
        "phi3",
        "gemma:7b",
        "qwen:7b",
    ]
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        timeout: int = 120,  # Local models may be slower
        max_retries: int = 2
    ):
        super().__init__(timeout=timeout, max_retries=max_retries)
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=timeout
        )
    
    def get_default_model(self) -> str:
        return "llama3"
    
    def list_models(self) -> List[str]:
        return self.MODELS
    
    async def get_installed_models(self) -> List[str]:
        """Get list of actually installed models on Ollama server"""
        try:
            response = await self.client.get("/api/tags")
            if response.status_code == 200:
                data = response.json()
                return [m["name"] for m in data.get("models", [])]
        except Exception as e:
            logger.warning(f"[Ollama] Could not fetch models: {e}")
        return []
    
    async def _call_api(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> LLMResponse:
        """Make API call to Ollama"""
        
        # Ollama uses /api/chat for chat completions
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,  # Get complete response
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        try:
            response = await self.client.post(
                "/api/chat",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            # Parse Ollama response format
            message = data.get("message", {})
            
            # Ollama provides token counts differently
            prompt_tokens = data.get("prompt_eval_count")
            completion_tokens = data.get("eval_count")
            total_tokens = None
            if prompt_tokens and completion_tokens:
                total_tokens = prompt_tokens + completion_tokens
            
            return LLMResponse(
                response=message.get("content", ""),
                model=data.get("model", model),
                provider=self.provider.value,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                finish_reason=data.get("done_reason", "stop")
            )
            
        except httpx.ConnectError:
            error_msg = f"Cannot connect to Ollama at {self.base_url}. Is Ollama running?"
            logger.error(f"[Ollama] {error_msg}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=error_msg,
                error_type="connection_error"
            )
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
            logger.error(f"[Ollama] API error: {error_msg}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=error_msg,
                error_type="api_error"
            )
            
        except Exception as e:
            logger.error(f"[Ollama] Error: {str(e)}")
            return LLMResponse(
                response=None,
                model=model,
                provider=self.provider.value,
                error=str(e),
                error_type="unknown"
            )
    
    async def health_check(self) -> bool:
        """Check if Ollama server is running"""
        try:
            response = await self.client.get("/api/tags")
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"[Ollama] Health check failed: {e}")
            return False
    
    async def pull_model(self, model: str) -> bool:
        """Pull a model to Ollama (download if not present)"""
        try:
            logger.info(f"[Ollama] Pulling model: {model}")
            response = await self.client.post(
                "/api/pull",
                json={"name": model},
                timeout=600  # Models can be large
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"[Ollama] Failed to pull model: {e}")
            return False
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()
