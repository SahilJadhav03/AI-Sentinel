# ==================================
# RBAC (Role-Based Access Control)
# ==================================

from enum import Enum
from typing import List, Optional, Dict
from pydantic import BaseModel
from dataclasses import dataclass


class Role(str, Enum):
    """User roles"""
    ADMIN = "admin"           # Full access
    AUDITOR = "auditor"       # Read-only access to logs and stats
    DEVELOPER = "developer"   # Can test prompts, view own logs
    VIEWER = "viewer"         # Read-only stats only


class Permission(str, Enum):
    """Available permissions"""
    # Logs
    LOGS_READ = "logs:read"
    LOGS_EXPORT = "logs:export"
    LOGS_DELETE = "logs:delete"
    
    # Prompts
    PROMPTS_SUBMIT = "prompts:submit"
    PROMPTS_TEST = "prompts:test"
    
    # Stats
    STATS_READ = "stats:read"
    STATS_EXPORT = "stats:export"
    
    # Settings
    SETTINGS_READ = "settings:read"
    SETTINGS_WRITE = "settings:write"
    
    # API Keys
    KEYS_READ = "keys:read"
    KEYS_CREATE = "keys:create"
    KEYS_REVOKE = "keys:revoke"
    
    # Users
    USERS_READ = "users:read"
    USERS_CREATE = "users:create"
    USERS_UPDATE = "users:update"
    USERS_DELETE = "users:delete"


# Role -> Permissions mapping
ROLE_PERMISSIONS: Dict[Role, List[Permission]] = {
    Role.ADMIN: list(Permission),  # All permissions
    
    Role.AUDITOR: [
        Permission.LOGS_READ,
        Permission.LOGS_EXPORT,
        Permission.STATS_READ,
        Permission.STATS_EXPORT,
        Permission.SETTINGS_READ,
    ],
    
    Role.DEVELOPER: [
        Permission.LOGS_READ,  # Own logs only enforced elsewhere
        Permission.PROMPTS_SUBMIT,
        Permission.PROMPTS_TEST,
        Permission.STATS_READ,
        Permission.SETTINGS_READ,
        Permission.KEYS_READ,
    ],
    
    Role.VIEWER: [
        Permission.STATS_READ,
    ],
}


@dataclass
class User:
    """User model with RBAC"""
    id: str
    username: str
    email: str
    role: Role
    api_keys: List[str] = None
    is_active: bool = True
    
    def __post_init__(self):
        if self.api_keys is None:
            self.api_keys = []
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has specific permission"""
        if not self.is_active:
            return False
        return permission in ROLE_PERMISSIONS.get(self.role, [])
    
    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """Check if user has any of the specified permissions"""
        return any(self.has_permission(p) for p in permissions)
    
    def get_permissions(self) -> List[Permission]:
        """Get all user permissions"""
        return ROLE_PERMISSIONS.get(self.role, [])


class RBACChecker:
    """RBAC permission checker for FastAPI dependencies"""
    
    def __init__(self, required_permissions: List[Permission]):
        self.required_permissions = required_permissions
    
    def __call__(self, user: User) -> bool:
        """Check if user has all required permissions"""
        for permission in self.required_permissions:
            if not user.has_permission(permission):
                return False
        return True


def require_permissions(*permissions: Permission):
    """Decorator to require specific permissions"""
    def decorator(func):
        func._required_permissions = list(permissions)
        return func
    return decorator


# Permission groups for common use cases
class PermissionGroup:
    LOGS_FULL = [Permission.LOGS_READ, Permission.LOGS_EXPORT, Permission.LOGS_DELETE]
    LOGS_READ_ONLY = [Permission.LOGS_READ]
    ADMIN_ONLY = [Permission.USERS_CREATE, Permission.USERS_DELETE, Permission.SETTINGS_WRITE]
    DEVELOPER_ACCESS = [Permission.PROMPTS_SUBMIT, Permission.PROMPTS_TEST, Permission.LOGS_READ]
