"""
Configuration module for Dynamic Conversation SDK
"""
import os
from typing import Dict, Any
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class SDKConfig:
    """Main configuration class for the SDK"""
    
    # API Keys
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    
    # Data storage
    data_dir: Path = field(default_factory=lambda: Path.home() / ".dynamic_conv")
    cache_dir: Path = field(default_factory=lambda: Path.home() / ".dynamic_conv" / "cache")
    
    # Conversation settings
    max_conversation_history: int = 100
    context_window_size: int = 10
    temperature: float = 0.7
    
    # Mood detection
    mood_update_interval: int = 300  # seconds
    mood_history_days: int = 30
    
    # Health tracking
    health_sync_interval: int = 3600  # seconds
    enable_health_tracking: bool = True
    
    # Voice settings
    enable_voice: bool = True
    voice_language: str = "en-US"
    voice_speed: float = 1.0
    
    # Calendar settings
    enable_calendar: bool = True
    calendar_provider: str = "google"  # google, apple, outlook
    
    # Platform settings
    platform: str = "auto"  # auto, mobile, wearable, desktop
    
    def __post_init__(self):
        """Create directories if they don't exist"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "max_conversation_history": self.max_conversation_history,
            "context_window_size": self.context_window_size,
            "temperature": self.temperature,
            "mood_update_interval": self.mood_update_interval,
            "health_sync_interval": self.health_sync_interval,
            "enable_health_tracking": self.enable_health_tracking,
            "enable_voice": self.enable_voice,
            "voice_language": self.voice_language,
            "enable_calendar": self.enable_calendar,
            "calendar_provider": self.calendar_provider,
            "platform": self.platform,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SDKConfig":
        """Create config from dictionary"""
        return cls(**data)

