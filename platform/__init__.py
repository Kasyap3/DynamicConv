"""
Platform module for Dynamic Conversation SDK
"""
from platform.platform_adapter import PlatformAdapter, PlatformType
from platform.device_manager import DeviceManager, DeviceCapability
from platform.api_client import APIClient

__all__ = [
    "PlatformAdapter",
    "PlatformType",
    "DeviceManager",
    "DeviceCapability",
    "APIClient"
]

