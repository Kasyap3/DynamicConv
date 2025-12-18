"""
Platform Adapter module - Adapts SDK for different platforms
"""
import logging
import platform as sys_platform
from typing import Dict, Any, Optional
from enum import Enum

from config import SDKConfig

logger = logging.getLogger(__name__)

class PlatformType(Enum):
    """Supported platform types"""
    MOBILE = "mobile"
    WEARABLE = "wearable"
    DESKTOP = "desktop"
    WEB = "web"
    AUTO = "auto"

class PlatformAdapter:
    """Adapts SDK behavior for different platforms"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.platform = self._detect_platform()
        self.platform_specific_config = self._get_platform_config()
    
    def _detect_platform(self) -> PlatformType:
        """Auto-detect the platform"""
        if self.config.platform != "auto":
            try:
                return PlatformType(self.config.platform)
            except ValueError:
                logger.warning(f"Invalid platform config: {self.config.platform}")
        
        # Auto-detect
        system = sys_platform.system().lower()
        machine = sys_platform.machine().lower()
        
        # Check for mobile platforms
        if system in ["android", "ios"]:
            return PlatformType.MOBILE
        
        # Check for wearable (simplified detection)
        if "watch" in machine or "wear" in machine:
            return PlatformType.WEARABLE
        
        # Default to desktop
        return PlatformType.DESKTOP
    
    def _get_platform_config(self) -> Dict[str, Any]:
        """Get platform-specific configuration"""
        configs = {
            PlatformType.MOBILE: {
                "voice_enabled": True,
                "compact_ui": True,
                "battery_optimized": True,
                "data_sync_interval": 300,  # 5 minutes
                "max_context_size": 5,
                "notification_enabled": True
            },
            PlatformType.WEARABLE: {
                "voice_enabled": True,
                "compact_ui": True,
                "battery_optimized": True,
                "data_sync_interval": 600,  # 10 minutes
                "max_context_size": 3,
                "notification_enabled": True,
                "minimal_responses": True
            },
            PlatformType.DESKTOP: {
                "voice_enabled": True,
                "compact_ui": False,
                "battery_optimized": False,
                "data_sync_interval": 60,  # 1 minute
                "max_context_size": 10,
                "notification_enabled": True
            },
            PlatformType.WEB: {
                "voice_enabled": False,  # Browser limitations
                "compact_ui": False,
                "battery_optimized": False,
                "data_sync_interval": 30,
                "max_context_size": 10,
                "notification_enabled": False
            }
        }
        
        return configs.get(self.platform, configs[PlatformType.DESKTOP])
    
    def adapt_config(self) -> SDKConfig:
        """Adapt SDK config for the platform"""
        platform_config = self.platform_specific_config
        
        # Update config based on platform
        if "data_sync_interval" in platform_config:
            self.config.health_sync_interval = platform_config["data_sync_interval"]
        
        if "max_context_size" in platform_config:
            self.config.context_window_size = platform_config["max_context_size"]
        
        if "voice_enabled" in platform_config:
            self.config.enable_voice = platform_config["voice_enabled"]
        
        logger.info(f"Adapted config for platform: {self.platform.value}")
        return self.config
    
    def get_platform_info(self) -> Dict[str, Any]:
        """Get information about the current platform"""
        return {
            "platform": self.platform.value,
            "system": sys_platform.system(),
            "machine": sys_platform.machine(),
            "processor": sys_platform.processor(),
            "platform_config": self.platform_specific_config
        }
    
    def optimize_for_platform(self):
        """Apply platform-specific optimizations"""
        logger.info(f"Optimizing for platform: {self.platform.value}")
        
        if self.platform == PlatformType.WEARABLE:
            # Wearable optimizations
            self.config.max_conversation_history = 20
            self.config.enable_voice = True
        elif self.platform == PlatformType.MOBILE:
            # Mobile optimizations
            self.config.max_conversation_history = 50
        elif self.platform == PlatformType.DESKTOP:
            # Desktop - no special optimizations needed
            pass

