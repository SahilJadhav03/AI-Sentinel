# ==========================================
# Configuration Manager for Desktop App
# ==========================================

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from cryptography.fernet import Fernet


class ConfigManager:
    """
    Manages application configuration with encrypted API key storage.
    Config stored in user's AppData folder.
    """
    
    def __init__(self):
        self.config_dir = Path.home() / "AppData" / "Local" / "AI Sentinel"
        self.config_file = self.config_dir / "config.json"
        self.key_file = self.config_dir / "key.bin"
        
        # Create config directory if it doesn't exist
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate or load encryption key
        self.cipher = self._get_cipher()
        
        # Load config
        self.config = self._load_config()
    
    def _get_cipher(self) -> Fernet:
        """Get or create Fernet cipher for encryption"""
        if self.key_file.exists():
            with open(self.key_file, 'rb') as f:
                key = f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
        
        return Fernet(key)
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
                return self._get_default_config()
        else:
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "api_key_encrypted": None,
            "gateway_api_key": "desktop-app-key-" + os.urandom(8).hex(),
            "default_model": "gpt-3.5-turbo",
            "temperature": 0.7,
            "max_tokens": 1000,
            "theme": "dark",
            "database_path": str(self.config_dir / "audit_logs.db")
        }
    
    def save(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self.config[key] = value
        self.save()
    
    def get_openai_key(self) -> Optional[str]:
        """Get decrypted OpenAI API key"""
        encrypted = self.config.get("api_key_encrypted")
        if not encrypted:
            return None
        
        try:
            decrypted = self.cipher.decrypt(encrypted.encode())
            return decrypted.decode()
        except Exception as e:
            print(f"Error decrypting API key: {e}")
            return None
    
    def set_openai_key(self, api_key: str):
        """Set encrypted OpenAI API key"""
        try:
            encrypted = self.cipher.encrypt(api_key.encode())
            self.config["api_key_encrypted"] = encrypted.decode()
            self.save()
        except Exception as e:
            print(f"Error encrypting API key: {e}")
    
    def has_openai_key(self) -> bool:
        """Check if OpenAI API key is configured"""
        return self.config.get("api_key_encrypted") is not None
    
    def get_gateway_api_key(self) -> str:
        """Get gateway API key (for local backend auth)"""
        return self.config["gateway_api_key"]
    
    def export_env(self) -> Dict[str, str]:
        """Export configuration as environment variables for backend"""
        openai_key = self.get_openai_key()
        if not openai_key:
            openai_key = "not-configured"
        
        return {
            "OPENAI_API_KEY": openai_key,
            "API_KEY": self.get_gateway_api_key(),
            "API_SECRET_KEY": self.get_gateway_api_key() + "-secret",
            "DATABASE_URL": f"sqlite:///{self.config['database_path']}",
            "LOG_LEVEL": "WARNING"
        }


# Global config instance
config = ConfigManager()
