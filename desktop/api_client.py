# ==================================
# API Client for Desktop App
# ==================================

import httpx
from typing import Dict, Any, Optional, List
import asyncio


class APIClient:
    """
    HTTP client for communicating with local FastAPI backend.
    Wraps all API calls in async methods.
    """
    
    def __init__(self, base_url: str, api_key: str):
        """
        Args:
            base_url: Backend server URL (e.g., http://127.0.0.1:8000)
            api_key: API key for authentication
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={"X-API-Key": self.api_key}
        )
    
    async def health_check(self) -> Dict[str, Any]:
        """Check backend server health"""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    async def submit_prompt(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Submit prompt to LLM gateway.
        
        Args:
            prompt: User prompt
            model: LLM model to use
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            session_id: Session identifier
            
        Returns:
            API response with LLM output and security analysis
        """
        payload = {"prompt": prompt}
        
        if model:
            payload["model"] = model
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens:
            payload["max_tokens"] = max_tokens
        if session_id:
            payload["session_id"] = session_id
        
        try:
            response = await self.client.post(
                f"{self.base_url}/v1/completion",
                json=payload
            )
            
            # Return response even if status is 403 (blocked)
            return {
                "status_code": response.status_code,
                "data": response.json()
            }
            
        except httpx.HTTPStatusError as e:
            return {
                "status_code": e.response.status_code,
                "error": str(e),
                "data": e.response.json() if e.response.content else {}
            }
        except Exception as e:
            return {
                "status_code": 500,
                "error": str(e),
                "data": {}
            }
    
    async def get_logs(
        self,
        limit: int = 100,
        offset: int = 0,
        session_id: Optional[str] = None,
        blocked_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Retrieve audit logs from backend.
        
        Args:
            limit: Max number of logs
            offset: Pagination offset
            session_id: Filter by session
            blocked_only: Only blocked requests
            
        Returns:
            List of log entries
        """
        params = {
            "limit": limit,
            "offset": offset,
            "blocked_only": blocked_only
        }
        
        if session_id:
            params["session_id"] = session_id
        
        try:
            response = await self.client.get(
                f"{self.base_url}/v1/logs",
                params=params
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching logs: {e}")
            return []
    
    async def get_log_by_id(self, log_id: int) -> Optional[Dict[str, Any]]:
        """Get specific log entry by ID"""
        try:
            response = await self.client.get(
                f"{self.base_url}/v1/logs/{log_id}"
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching log {log_id}: {e}")
            return None
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()


# Synchronous wrapper for Qt integration
class SyncAPIClient:
    """Synchronous wrapper around async API client for Qt signals/slots"""
    
    def __init__(self, base_url: str, api_key: str):
        self.client = APIClient(base_url, api_key)
    
    def _run_async(self, coro):
        """Run async coroutine synchronously"""
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(coro)
        finally:
            loop.close()
    
    def health_check(self) -> Dict[str, Any]:
        return self._run_async(self.client.health_check())
    
    def submit_prompt(self, prompt: str, **kwargs) -> Dict[str, Any]:
        return self._run_async(self.client.submit_prompt(prompt, **kwargs))
    
    def get_logs(self, **kwargs) -> List[Dict[str, Any]]:
        return self._run_async(self.client.get_logs(**kwargs))
    
    def get_log_by_id(self, log_id: int) -> Optional[Dict[str, Any]]:
        return self._run_async(self.client.get_log_by_id(log_id))
    
    def close(self):
        self._run_async(self.client.close())
