# ==================================
# Rate Limiter Middleware
# ==================================

from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import time
import logging
from typing import Dict, Tuple, Optional
from dataclasses import dataclass, field
from collections import defaultdict
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class RateLimitState:
    """Track rate limit state for a client"""
    requests: int = 0
    window_start: float = field(default_factory=time.time)


class InMemoryRateLimiter:
    """
    Simple in-memory rate limiter.
    For production, use Redis-backed limiter (slowapi).
    """
    
    def __init__(
        self,
        requests_per_minute: int = 100,
        enabled: bool = True
    ):
        self.requests_per_minute = requests_per_minute
        self.window_seconds = 60
        self.enabled = enabled
        self._state: Dict[str, RateLimitState] = {}
        self._lock = asyncio.Lock()
    
    def _get_client_key(self, request: Request) -> str:
        """Get unique key for client (IP + optional user ID)"""
        client_ip = request.client.host if request.client else "unknown"
        user_id = getattr(request.state, "user_id", None)
        
        if user_id:
            return f"{client_ip}:{user_id}"
        return client_ip
    
    async def check_rate_limit(self, request: Request) -> Tuple[bool, Dict]:
        """
        Check if request is within rate limit.
        
        Returns:
            (allowed, headers_dict)
        """
        if not self.enabled:
            return True, {}
        
        client_key = self._get_client_key(request)
        current_time = time.time()
        
        async with self._lock:
            if client_key not in self._state:
                self._state[client_key] = RateLimitState()
            
            state = self._state[client_key]
            
            # Check if window has expired
            if current_time - state.window_start >= self.window_seconds:
                # Reset window
                state.requests = 0
                state.window_start = current_time
            
            # Check limit
            remaining = self.requests_per_minute - state.requests
            reset_time = int(state.window_start + self.window_seconds)
            
            headers = {
                "X-RateLimit-Limit": str(self.requests_per_minute),
                "X-RateLimit-Remaining": str(max(0, remaining - 1)),
                "X-RateLimit-Reset": str(reset_time)
            }
            
            if state.requests >= self.requests_per_minute:
                logger.warning(f"Rate limit exceeded for {client_key}")
                return False, headers
            
            # Increment counter
            state.requests += 1
            return True, headers
    
    async def cleanup_old_entries(self):
        """Remove expired entries to prevent memory leaks"""
        current_time = time.time()
        async with self._lock:
            expired = [
                key for key, state in self._state.items()
                if current_time - state.window_start >= self.window_seconds * 2
            ]
            for key in expired:
                del self._state[key]


class RateLimitMiddleware:
    """FastAPI middleware for rate limiting"""
    
    def __init__(
        self,
        app,
        requests_per_minute: int = 100,
        enabled: bool = True,
        exclude_paths: list = None
    ):
        self.app = app
        self.limiter = InMemoryRateLimiter(
            requests_per_minute=requests_per_minute,
            enabled=enabled
        )
        self.exclude_paths = exclude_paths or ["/health", "/docs", "/openapi.json"]
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        # Check if path is excluded
        path = scope.get("path", "")
        if any(path.startswith(exc) for exc in self.exclude_paths):
            await self.app(scope, receive, send)
            return
        
        # Create request object
        request = Request(scope, receive)
        
        # Check rate limit
        allowed, headers = await self.limiter.check_rate_limit(request)
        
        if not allowed:
            response = JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": "Rate limit exceeded. Please try again later.",
                    "retry_after": headers.get("X-RateLimit-Reset")
                },
                headers=headers
            )
            await response(scope, receive, send)
            return
        
        # Add headers to response
        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                # Add rate limit headers
                response_headers = list(message.get("headers", []))
                for key, value in headers.items():
                    response_headers.append((key.encode(), value.encode()))
                message["headers"] = response_headers
            await send(message)
        
        await self.app(scope, receive, send_with_headers)


def create_rate_limiter(
    requests_per_minute: int = 100,
    enabled: bool = True
) -> InMemoryRateLimiter:
    """Factory function for rate limiter"""
    return InMemoryRateLimiter(
        requests_per_minute=requests_per_minute,
        enabled=enabled
    )
