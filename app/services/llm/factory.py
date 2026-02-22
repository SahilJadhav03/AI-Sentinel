# ==================================
# LLM Client Factory with Fallback
# ==================================

from typing import Optional, Dict, Type
import logging

from app.services.llm.base import BaseLLMClient, LLMProvider, LLMResponse
from app.services.llm.ollama_client import OllamaClient
from app.services.llm.together_client import TogetherClient
from app.services.llm.openai_client import OpenAIClient

logger = logging.getLogger(__name__)


class LLMClientFactory:
    """
    Factory for creating LLM clients with automatic fallback.
    
    Fallback chain:
    1. Ollama (if running locally)
    2. Together.ai (if API key available)
    3. OpenAI (if API key available)
    """
    
    _providers: Dict[LLMProvider, Type[BaseLLMClient]] = {
        LLMProvider.OLLAMA: OllamaClient,
        LLMProvider.TOGETHER: TogetherClient,
        LLMProvider.OPENAI: OpenAIClient,
    }
    
    _instances: Dict[LLMProvider, BaseLLMClient] = {}
    
    @classmethod
    def get_client(
        cls,
        provider: str = "ollama",
        ollama_url: str = "http://localhost:11434",
        together_api_key: Optional[str] = None,
        openai_api_key: Optional[str] = None,
        **kwargs
    ) -> BaseLLMClient:
        """
        Get LLM client for specified provider.
        
        Args:
            provider: Provider name ("ollama", "together", "openai")
            ollama_url: Ollama server URL
            together_api_key: Together.ai API key
            openai_api_key: OpenAI API key
            **kwargs: Additional client parameters
            
        Returns:
            Configured LLM client
        """
        provider_enum = LLMProvider(provider.lower())
        
        # Check cache
        if provider_enum in cls._instances:
            return cls._instances[provider_enum]
        
        # Create new client
        if provider_enum == LLMProvider.OLLAMA:
            client = OllamaClient(base_url=ollama_url, **kwargs)
        elif provider_enum == LLMProvider.TOGETHER:
            if not together_api_key:
                raise ValueError("Together.ai requires API key")
            client = TogetherClient(api_key=together_api_key, **kwargs)
        elif provider_enum == LLMProvider.OPENAI:
            if not openai_api_key:
                raise ValueError("OpenAI requires API key")
            client = OpenAIClient(api_key=openai_api_key, **kwargs)
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        cls._instances[provider_enum] = client
        return client
    
    @classmethod
    async def get_available_client(
        cls,
        preferred: str = "ollama",
        ollama_url: str = "http://localhost:11434",
        together_api_key: Optional[str] = None,
        openai_api_key: Optional[str] = None,
    ) -> Optional[BaseLLMClient]:
        """
        Get first available client with health check.
        Implements fallback chain.
        
        Args:
            preferred: Preferred provider to try first
            
        Returns:
            Available client or None
        """
        # Build order based on preference
        order = [preferred]
        for p in ["ollama", "together", "openai"]:
            if p not in order:
                order.append(p)
        
        for provider in order:
            try:
                # Skip if no API key for paid providers
                if provider == "together" and not together_api_key:
                    continue
                if provider == "openai" and not openai_api_key:
                    continue
                
                client = cls.get_client(
                    provider=provider,
                    ollama_url=ollama_url,
                    together_api_key=together_api_key,
                    openai_api_key=openai_api_key
                )
                
                # Health check
                if await client.health_check():
                    logger.info(f"Using LLM provider: {provider}")
                    return client
                else:
                    logger.warning(f"Provider {provider} failed health check")
                    
            except Exception as e:
                logger.warning(f"Provider {provider} unavailable: {e}")
                continue
        
        logger.error("No LLM providers available!")
        return None
    
    @classmethod
    def list_providers(cls) -> list:
        """List all supported providers"""
        return [p.value for p in LLMProvider]
    
    @classmethod
    async def close_all(cls):
        """Close all cached clients"""
        for client in cls._instances.values():
            if hasattr(client, 'close'):
                await client.close()
        cls._instances.clear()


# Convenience function
async def get_llm_client(
    provider: str = "ollama",
    **kwargs
) -> BaseLLMClient:
    """Get configured LLM client"""
    return LLMClientFactory.get_client(provider, **kwargs)


async def get_best_available_client(**kwargs) -> Optional[BaseLLMClient]:
    """Get best available LLM client with fallback"""
    return await LLMClientFactory.get_available_client(**kwargs)
