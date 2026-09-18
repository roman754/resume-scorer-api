"""
Configuration management for the application.
Loads settings from environment variables and YAML config files.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # LLM Configuration (Groq - Free!)
    groq_api_key: str = Field(..., env="GROQ_API_KEY")
    llm_model: str = Field(default="mixtral-8x7b-32768", env="LLM_MODEL")
    llm_provider: str = Field(default="groq", env="LLM_PROVIDER")
    
    # Application Configuration
    app_env: str = Field(default="development", env="APP_ENV")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Scoring Configuration
    min_score: int = Field(default=0, env="MIN_SCORE")
    max_score: int = Field(default=100, env="MAX_SCORE")
    calibration_threshold: int = Field(default=15, env="CALIBRATION_THRESHOLD")
    
    # LLM Configuration
    max_tokens: int = Field(default=2000, env="MAX_TOKENS")
    temperature: float = Field(default=0.3, env="TEMPERATURE")
    max_retries: int = Field(default=3, env="MAX_RETRIES")
    retry_delay: int = Field(default=2, env="RETRY_DELAY")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class ConfigManager:
    """Manages configuration from both environment and YAML files."""
    
    def __init__(self):
        self.settings = Settings()
        self.config_path = Path(__file__).parent.parent.parent / "config.yaml"
        self._config_data = self._load_yaml_config()
    
    def _load_yaml_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            return {}
        
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f) or {}
    
    def get_scoring_weights(self) -> Dict[str, float]:
        """Get scoring weights from config."""
        return self._config_data.get('scoring_weights', {
            'technical_skills': 0.35,
            'experience': 0.25,
            'education': 0.15,
            'soft_skills': 0.15,
            'achievements': 0.10
        })
    
    def get_calibration_config(self) -> Dict[str, Any]:
        """Get calibration settings."""
        return self._config_data.get('calibration', {
            'max_variance': 15,
            'normalization_method': 'minmax',
            'enable_smoothing': True,
            'smoothing_factor': 0.2
        })
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration."""
        default_llm = {
            'model': self.settings.llm_model,
            'extraction_temperature': 0.2,
            'scoring_temperature': 0.3,
            'max_tokens': self.settings.max_tokens,
            'max_chunk_size': 4000
        }
        return {**default_llm, **self._config_data.get('llm', {})}
    
    def get_document_config(self) -> Dict[str, Any]:
        """Get document processing configuration."""
        return self._config_data.get('document_processing', {
            'max_file_size_mb': 10,
            'supported_formats': ['pdf', 'txt'],
            'use_ocr_fallback': False
        })


# Global configuration instance
config_manager = ConfigManager()
