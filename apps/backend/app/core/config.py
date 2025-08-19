"""
Application configuration with YAML support and environment variable override
Configuration precedence: ENV > production.yaml > default.yaml
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List
from pydantic import BaseSettings, Field
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)

class ConfigLoader:
    """Configuration loader with YAML and environment variable support"""
    
    def __init__(self):
        self.config_root = Path(__file__).parent.parent.parent.parent / "config"
        self.loaded_configs = {}
        
    def load_yaml_config(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file"""
        config_path = self.config_root / filename
        
        if not config_path.exists():
            logger.warning(f"Config file {filename} not found, skipping")
            return {}
            
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}
                logger.info(f"Loaded configuration from {filename}")
                return config
        except yaml.YAMLError as e:
            logger.error(f"Error loading {filename}: {e}")
            return {}
    
    def get_nested_config(self, config_dict: Dict[str, Any], key_path: str, default=None):
        """Get nested configuration value using dot notation"""
        keys = key_path.split('.')
        current = config_dict
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default
        
        return current
    
    def load_all_configs(self) -> Dict[str, Any]:
        """Load all configuration files with precedence"""
        # Load default configuration
        default_config = self.load_yaml_config('default.yaml')
        
        # Load production configuration (overrides default)
        production_config = self.load_yaml_config('production.yaml')
        
        # Merge configurations: default < production < environment
        merged_config = self.deep_merge(default_config, production_config)
        
        return merged_config
    
    def deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def get_config_value(self, key_path: str, default=None):
        """Get configuration value with environment variable override"""
        # Environment variables have highest precedence
        env_var = key_path.upper().replace('.', '_')
        env_value = os.getenv(env_var)
        
        if env_value is not None:
            return env_value
        
        # Check loaded configurations
        all_configs = self.load_all_configs()
        yaml_value = self.get_nested_config(all_configs, key_path)
        
        if yaml_value is not None:
            return yaml_value
        
        return default

# Initialize config loader
config_loader = ConfigLoader()

class Settings(BaseSettings):
    """Application settings with YAML and environment variable support"""
    
    # Application settings
    APP_NAME: str = Field(default="Khmer AI Chatbot")
    DEBUG: bool = Field(default=False)
    VERSION: str = Field(default="1.0.0")
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    
    # Database configuration
    DATABASE_URL: str = Field(...)
    DB_POOL_SIZE: int = Field(default=5)
    DB_MAX_OVERFLOW: int = Field(default=10)
    
    # Redis configuration
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    
    # Authentication
    JWT_SECRET_KEY: str = Field(...)
    JWT_ALGORITHM: str = Field(default="HS256")
    JWT_EXPIRATION_MINUTES: int = Field(default=60)
    JWT_REFRESH_EXPIRATION_DAYS: int = Field(default=7)
    
    # OAuth2
    GOOGLE_CLIENT_ID: str = Field(...)
    GOOGLE_CLIENT_SECRET: str = Field(...)
    
    # Firebase
    FIREBASE_PROJECT_ID: str = Field(...)
    FIREBASE_PRIVATE_KEY: str = Field(...)
    FIREBASE_CLIENT_EMAIL: str = Field(...)
    
    # API Keys
    OPENAI_API_KEY: str = Field(...)
    GEMINI_API_KEY: str = Field(...)
    OPENROUTER_API_KEY: str = Field(...)
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None)
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str = Field(...)
    TELEGRAM_WEBHOOK_SECRET: str = Field(...)
    
    # Security
    HMAC_SECRET: str = Field(...)
    ENCRYPTION_KEY: str = Field(...)
    
    # Cloud configuration
    GCP_PROJECT: str = Field(...)
    GCLOUD_REGION: str = Field(default="us-central1")
    
    # URLs
    FRONTEND_URL: str = Field(default="http://localhost:3000")
    BACKEND_URL: str = Field(default="http://localhost:8000")
    TELEGRAM_WEBHOOK_URL: str = Field(default="http://localhost:8000/webhook/telegram")
    
    # Rate limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = Field(default=60)
    RATE_LIMIT_REQUESTS_PER_HOUR: int = Field(default=1000)
    
    # Cost controls
    DAILY_SPEND_CAP_USD: float = Field(default=100.0)
    MAX_COST_PER_REQUEST_USD: float = Field(default=0.01)
    
    # Feature flags
    FEATURE_VOICE_INPUT: bool = Field(default=True)
    FEATURE_IMAGE_UPLOAD: bool = Field(default=True)
    FEATURE_WEB_SEARCH: bool = Field(default=True)
    FEATURE_HOROSCOPE: bool = Field(default=True)
    
    # File upload
    MAX_FILE_SIZE: int = Field(default=5242880)  # 5MB
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        
        # Allow extra fields from YAML
        extra = "allow"
    
    def __init__(self, **kwargs):
        # Load configuration from YAML files
        yaml_config = config_loader.load_all_configs()
        
        # Override with YAML configuration
        yaml_settings = {}
        
        # Map YAML structure to settings
        yaml_mappings = {
            'app.name': 'APP_NAME',
            'app.debug': 'DEBUG',
            'app.host': 'HOST',
            'app.port': 'PORT',
            'database.url': 'DATABASE_URL',
            'database.pool_size': 'DB_POOL_SIZE',
            'database.max_overflow': 'DB_MAX_OVERFLOW',
            'redis.url': 'REDIS_URL',
            'auth.jwt.secret_key': 'JWT_SECRET_KEY',
            'auth.jwt.algorithm': 'JWT_ALGORITHM',
            'auth.jwt.access_token_expire_minutes': 'JWT_EXPIRATION_MINUTES',
            'auth.jwt.refresh_token_expire_days': 'JWT_REFRESH_EXPIRATION_DAYS',
            'auth.oauth.google.client_id': 'GOOGLE_CLIENT_ID',
            'auth.oauth.google.client_secret': 'GOOGLE_CLIENT_SECRET',
            'auth.firebase.project_id': 'FIREBASE_PROJECT_ID',
            'providers.openai.model': 'OPENAI_MODEL',
            'cost_control.daily_spend_cap_usd': 'DAILY_SPEND_CAP_USD',
            'cost_control.max_cost_per_request_usd': 'MAX_COST_PER_REQUEST_USD',
            'rate_limit.default.requests_per_minute': 'RATE_LIMIT_REQUESTS_PER_MINUTE',
            'rate_limit.default.requests_per_hour': 'RATE_LIMIT_REQUESTS_PER_HOUR',
            'features.voice_input': 'FEATURE_VOICE_INPUT',
            'features.image_upload': 'FEATURE_IMAGE_UPLOAD',
            'features.web_search': 'FEATURE_WEB_SEARCH',
            'features.horoscope': 'FEATURE_HOROSCOPE',
            'telegram.bot_token': 'TELEGRAM_BOT_TOKEN',
            'telegram.webhook_secret': 'TELEGRAM_WEBHOOK_SECRET',
            'urls.frontend_base': 'FRONTEND_URL',
            'urls.backend_base': 'BACKEND_URL',
            'urls.telegram_webhook': 'TELEGRAM_WEBHOOK_URL',
            'security.hmac.secret_key': 'HMAC_SECRET',
            'monitoring.prometheus.port': 'PROMETHEUS_PORT',
            'file_upload.max_file_size': 'MAX_FILE_SIZE',
        }
        
        # Apply YAML configuration
        for yaml_key, env_key in yaml_mappings.items():
            value = config_loader.get_config_value(yaml_key)
            if value is not None:
                yaml_settings[env_key] = value
        
        # Merge YAML settings with provided kwargs
        # Environment variables have highest precedence via BaseSettings
        merged_kwargs = {**yaml_settings, **kwargs}
        
        super().__init__(**merged_kwargs)
    
    # Security
    HMAC_SECRET_KEY: str = Field(..., env="HMAC_SECRET_KEY")
    RATE_LIMIT_PER_MINUTE: int = Field(60, env="RATE_LIMIT_PER_MINUTE")
    CORS_ORIGINS: List[str] = Field(["http://localhost:3000"], env="CORS_ORIGINS")
    
    # Observability
    SENTRY_DSN: Optional[str] = Field(None, env="SENTRY_DSN")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")
    PROMETHEUS_METRICS_PORT: int = Field(8000, env="PROMETHEUS_METRICS_PORT")
    
    # GCP
    GCP_PROJECT_ID: str = Field(..., env="GCP_PROJECT_ID")
    GCP_REGION: str = Field("asia-southeast1", env="GCP_REGION")
    SERVICE_NAME: str = Field("khmer-chatbot-api", env="SERVICE_NAME")
    IMAGE_NAME: str = Field("gcr.io/${GCP_PROJECT_ID}/${SERVICE_NAME}", env="IMAGE_NAME")
    
    # MCP Server
    MCP_SERVER_URL: str = Field("http://localhost:8080", env="MCP_SERVER_URL")
    MCP_API_KEY: str = Field(..., env="MCP_API_KEY")
    
    # Feature Flags
    ENABLE_VOICE_TRANSCRIPTION: bool = Field(True, env="ENABLE_VOICE_TRANSCRIPTION")
    ENABLE_IMAGE_ANALYSIS: bool = Field(True, env="ENABLE_IMAGE_ANALYSIS")
    ENABLE_OFFLINE_MODE: bool = Field(True, env="ENABLE_OFFLINE_MODE")
    ENABLE_METRICS: bool = Field(True, env="ENABLE_METRICS")
    
    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("ALLOWED_HOSTS", pre=True)
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [host.strip() for host in v.split(",")]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
