"""
Configuration Management for Voice Assistant

Handles API keys, system settings, and environment configuration.
Supports both environment variables and configuration files.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class VoiceSettings:
    """Voice synthesis configuration settings."""
    speed: float = 150.0  # Words per minute
    pitch: float = 0.0    # Pitch adjustment (-50 to 50)
    voice_id: str = "default"  # Voice selection
    volume: float = 0.9   # Volume level (0.0 to 1.0)


@dataclass
class PerformanceSettings:
    """Performance and resource configuration."""
    max_concurrent_users: int = 5
    max_conversation_history: int = 100
    max_memory_usage_mb: int = 500
    speech_recognition_timeout: int = 5
    ai_response_timeout: int = 10
    voice_synthesis_timeout: int = 3


@dataclass
class Config:
    """Main configuration class for the Voice Assistant system."""
    
    # API Configuration
    gemini_api_key: str = ""
    
    # Audio Configuration
    sample_rate: int = 16000
    audio_chunk_size: int = 1024
    supported_formats: list = field(default_factory=lambda: ["wav", "mp3", "flac"])
    
    # Speech Recognition Configuration
    recognition_language: str = "en-US"
    confidence_threshold: float = 0.7
    
    # Voice Synthesis Configuration
    voice_settings: VoiceSettings = field(default_factory=VoiceSettings)
    
    # Data Storage Configuration
    data_directory: str = "data"
    conversations_file: str = "conversations.csv"
    analytics_file: str = "analytics.csv"
    
    # Performance Configuration
    performance: PerformanceSettings = field(default_factory=PerformanceSettings)
    
    # Logging Configuration
    log_level: str = "INFO"
    log_file: str = "voice_assistant.log"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Development Configuration
    debug_mode: bool = False
    enable_fallback_responses: bool = True
    
    @classmethod
    def from_env(cls) -> 'Config':
        """Create configuration from environment variables."""
        config = cls()
        
        # Load API keys from environment
        config.gemini_api_key = os.getenv("GEMINI_API_KEY", "")
        
        # Load optional configuration from environment
        config.recognition_language = os.getenv("RECOGNITION_LANGUAGE", config.recognition_language)
        config.confidence_threshold = float(os.getenv("CONFIDENCE_THRESHOLD", config.confidence_threshold))
        config.log_level = os.getenv("LOG_LEVEL", config.log_level)
        config.debug_mode = os.getenv("DEBUG_MODE", "false").lower() == "true"
        
        # Load performance settings
        config.performance.max_concurrent_users = int(os.getenv("MAX_CONCURRENT_USERS", config.performance.max_concurrent_users))
        config.performance.max_memory_usage_mb = int(os.getenv("MAX_MEMORY_MB", config.performance.max_memory_usage_mb))
        
        # Load voice settings
        config.voice_settings.speed = float(os.getenv("VOICE_SPEED", config.voice_settings.speed))
        config.voice_settings.pitch = float(os.getenv("VOICE_PITCH", config.voice_settings.pitch))
        config.voice_settings.voice_id = os.getenv("VOICE_ID", config.voice_settings.voice_id)
        
        return config
    
    @classmethod
    def from_file(cls, config_path: str) -> 'Config':
        """Load configuration from JSON file."""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_file, 'r') as f:
            config_data = json.load(f)
        
        config = cls()
        
        # Update configuration with file data
        for key, value in config_data.items():
            if hasattr(config, key):
                if key == "voice_settings" and isinstance(value, dict):
                    config.voice_settings = VoiceSettings(**value)
                elif key == "performance" and isinstance(value, dict):
                    config.performance = PerformanceSettings(**value)
                else:
                    setattr(config, key, value)
        
        return config
    
    def to_file(self, config_path: str) -> None:
        """Save configuration to JSON file."""
        config_data = {
            "gemini_api_key": self.gemini_api_key,
            "sample_rate": self.sample_rate,
            "audio_chunk_size": self.audio_chunk_size,
            "supported_formats": self.supported_formats,
            "recognition_language": self.recognition_language,
            "confidence_threshold": self.confidence_threshold,
            "voice_settings": {
                "speed": self.voice_settings.speed,
                "pitch": self.voice_settings.pitch,
                "voice_id": self.voice_settings.voice_id,
                "volume": self.voice_settings.volume,
            },
            "data_directory": self.data_directory,
            "conversations_file": self.conversations_file,
            "analytics_file": self.analytics_file,
            "performance": {
                "max_concurrent_users": self.performance.max_concurrent_users,
                "max_conversation_history": self.performance.max_conversation_history,
                "max_memory_usage_mb": self.performance.max_memory_usage_mb,
                "speech_recognition_timeout": self.performance.speech_recognition_timeout,
                "ai_response_timeout": self.performance.ai_response_timeout,
                "voice_synthesis_timeout": self.performance.voice_synthesis_timeout,
            },
            "log_level": self.log_level,
            "log_file": self.log_file,
            "log_format": self.log_format,
            "debug_mode": self.debug_mode,
            "enable_fallback_responses": self.enable_fallback_responses,
        }
        
        config_file = Path(config_path)
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def validate(self) -> None:
        """Validate configuration settings."""
        errors = []
        
        # Validate API key (warning only, not required for basic setup)
        if not self.gemini_api_key:
            print("Warning: Gemini API key not configured. AI features will not work.")
        
        # Validate confidence threshold
        if not 0.0 <= self.confidence_threshold <= 1.0:
            errors.append("Confidence threshold must be between 0.0 and 1.0")
        
        # Validate voice settings
        if not 50 <= self.voice_settings.speed <= 300:
            errors.append("Voice speed must be between 50 and 300 WPM")
        
        if not -50 <= self.voice_settings.pitch <= 50:
            errors.append("Voice pitch must be between -50 and 50")
        
        if not 0.0 <= self.voice_settings.volume <= 1.0:
            errors.append("Voice volume must be between 0.0 and 1.0")
        
        # Validate performance settings
        if self.performance.max_concurrent_users < 1:
            errors.append("Max concurrent users must be at least 1")
        
        if self.performance.max_memory_usage_mb < 100:
            errors.append("Max memory usage must be at least 100MB")
        
        if errors:
            raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")
    
    def get_data_path(self, filename: str) -> Path:
        """Get full path for data file."""
        return Path(self.data_directory) / filename
    
    def ensure_data_directory(self) -> None:
        """Ensure data directory exists."""
        data_dir = Path(self.data_directory)
        data_dir.mkdir(parents=True, exist_ok=True)


# Global configuration instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = Config.from_env()
    return _config


def set_config(config: Config) -> None:
    """Set the global configuration instance."""
    global _config
    config.validate()
    _config = config


def load_config_from_file(config_path: str) -> Config:
    """Load and set configuration from file."""
    config = Config.from_file(config_path)
    set_config(config)
    return config