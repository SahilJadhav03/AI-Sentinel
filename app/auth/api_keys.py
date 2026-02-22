# ==================================
# API Key Management Service
# ==================================

import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
import logging
import json

logger = logging.getLogger(__name__)


@dataclass
class APIKey:
    """API Key model"""
    id: str
    name: str
    key_hash: str
    key_prefix: str  # First 8 chars for identification
    user_id: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
    is_active: bool = True
    rate_limit: int = 100  # requests per minute
    scopes: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self) -> bool:
        return self.is_active and not self.is_expired()


class APIKeyManager:
    """Manages API keys with CRUD operations"""
    
    # In-memory storage (use database in production)
    _keys: Dict[str, APIKey] = {}
    _key_hashes: Dict[str, str] = {}  # hash -> key_id mapping
    
    @classmethod
    def generate_key(cls) -> str:
        """Generate a new API key"""
        return f"sk-sentinel-{secrets.token_urlsafe(32)}"
    
    @classmethod
    def hash_key(cls, key: str) -> str:
        """Hash API key for storage"""
        return hashlib.sha256(key.encode()).hexdigest()
    
    @classmethod
    def create_key(
        cls,
        name: str,
        user_id: str,
        expires_in_days: Optional[int] = None,
        rate_limit: int = 100,
        scopes: List[str] = None
    ) -> tuple[str, APIKey]:
        """
        Create a new API key.
        Returns (plain_key, api_key_object).
        Plain key is only shown once!
        """
        plain_key = cls.generate_key()
        key_hash = cls.hash_key(plain_key)
        key_id = secrets.token_hex(8)
        
        expires_at = None
        if expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
        
        api_key = APIKey(
            id=key_id,
            name=name,
            key_hash=key_hash,
            key_prefix=plain_key[:15],  # "sk-sentinel-xxx"
            user_id=user_id,
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            rate_limit=rate_limit,
            scopes=scopes or []
        )
        
        cls._keys[key_id] = api_key
        cls._key_hashes[key_hash] = key_id
        
        logger.info(f"Created API key: {api_key.key_prefix}... for user {user_id}")
        return plain_key, api_key
    
    @classmethod
    def validate_key(cls, plain_key: str) -> Optional[APIKey]:
        """Validate an API key and return the key object if valid"""
        key_hash = cls.hash_key(plain_key)
        key_id = cls._key_hashes.get(key_hash)
        
        if not key_id:
            return None
        
        api_key = cls._keys.get(key_id)
        if not api_key or not api_key.is_valid():
            return None
        
        # Update last used
        api_key.last_used_at = datetime.utcnow()
        return api_key
    
    @classmethod
    def revoke_key(cls, key_id: str) -> bool:
        """Revoke an API key"""
        if key_id not in cls._keys:
            return False
        
        api_key = cls._keys[key_id]
        api_key.is_active = False
        
        # Remove from hash mapping
        if api_key.key_hash in cls._key_hashes:
            del cls._key_hashes[api_key.key_hash]
        
        logger.info(f"Revoked API key: {api_key.key_prefix}...")
        return True
    
    @classmethod
    def rotate_key(cls, key_id: str) -> Optional[tuple[str, APIKey]]:
        """Rotate an API key (revoke old, create new with same settings)"""
        old_key = cls._keys.get(key_id)
        if not old_key:
            return None
        
        # Revoke old
        cls.revoke_key(key_id)
        
        # Create new with same settings
        return cls.create_key(
            name=old_key.name,
            user_id=old_key.user_id,
            expires_in_days=None,  # Reset expiration
            rate_limit=old_key.rate_limit,
            scopes=old_key.scopes
        )
    
    @classmethod
    def list_keys(cls, user_id: Optional[str] = None) -> List[APIKey]:
        """List API keys (optionally filtered by user)"""
        keys = list(cls._keys.values())
        if user_id:
            keys = [k for k in keys if k.user_id == user_id]
        return keys
    
    @classmethod
    def get_key(cls, key_id: str) -> Optional[APIKey]:
        """Get API key by ID"""
        return cls._keys.get(key_id)
    
    @classmethod
    def update_rate_limit(cls, key_id: str, rate_limit: int) -> bool:
        """Update rate limit for a key"""
        if key_id not in cls._keys:
            return False
        cls._keys[key_id].rate_limit = rate_limit
        return True


# Pydantic models for API
from pydantic import BaseModel

class CreateAPIKeyRequest(BaseModel):
    name: str
    expires_in_days: Optional[int] = None
    rate_limit: int = 100
    scopes: List[str] = []

class APIKeyResponse(BaseModel):
    id: str
    name: str
    key_prefix: str
    created_at: datetime
    expires_at: Optional[datetime]
    last_used_at: Optional[datetime]
    is_active: bool
    rate_limit: int
    scopes: List[str]
    
class CreateAPIKeyResponse(APIKeyResponse):
    key: str  # Plain key, only shown once
