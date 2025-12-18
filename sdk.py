"""
Main SDK class for Dynamic Conversation
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from config import SDKConfig
from conversation_agent import ConversationAgent
from data_collector import DataCollector
from calendar_manager import CalendarManager
from voice_handler import VoiceHandler

logger = logging.getLogger(__name__)

class DynamicConversationSDK:
    """Main SDK class for Dynamic Conversation"""
    
    def __init__(self, config: Optional[SDKConfig] = None):
        """Initialize the SDK"""
        self.config = config or SDKConfig()
        self.agent: Optional[ConversationAgent] = None
        self.data_collector: Optional[DataCollector] = None
        self.calendar_manager: Optional[CalendarManager] = None
        self.voice_handler: Optional[VoiceHandler] = None
        
        self._initialized = False
    
    def initialize(self):
        """Initialize all SDK components"""
        if self._initialized:
            logger.warning("SDK already initialized")
            return
        
        logger.info("Initializing Dynamic Conversation SDK...")
        
        try:
            # Initialize components
            self.data_collector = DataCollector(self.config)
            self.calendar_manager = CalendarManager(self.config)
            self.voice_handler = VoiceHandler(self.config)
            self.agent = ConversationAgent(self.config)
            
            # Sync initial data
            if self.config.enable_health_tracking:
                self.data_collector.sync_all_data()
            
            self._initialized = True
            logger.info("SDK initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing SDK: {e}")
            raise
    
    def chat(self, message: str, use_voice: bool = False) -> str:
        """Send a message and get a response"""
        if not self._initialized:
            self.initialize()
        
        return self.agent.chat(message, use_voice=use_voice)
    
    def schedule_event(
        self,
        title: str,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        description: Optional[str] = None,
        location: Optional[str] = None
    ) -> Dict[str, Any]:
        """Schedule a calendar event"""
        if not self._initialized:
            self.initialize()
        
        return self.agent.schedule_event(
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description
        )
    
    def get_upcoming_events(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get upcoming calendar events"""
        if not self._initialized:
            self.initialize()
        
        return self.agent.get_upcoming_events(hours=hours)
    
    def sync_data(self):
        """Manually sync all data sources"""
        if not self._initialized:
            self.initialize()
        
        self.data_collector.sync_all_data()
    
    def get_user_context(self) -> Dict[str, Any]:
        """Get current user context"""
        if not self._initialized:
            self.initialize()
        
        return self.data_collector.get_recent_context()
    
    def update_mood(self, mood_data: Dict[str, Any]):
        """Manually update user mood"""
        if not self._initialized:
            self.initialize()
        
        self.data_collector.collect_mood_data(mood_data)
    
    def enable_voice(self, enabled: bool = True):
        """Enable or disable voice features"""
        self.config.enable_voice = enabled
        if self.voice_handler:
            self.voice_handler.enabled = enabled
    
    def set_platform(self, platform: str):
        """Set the platform (mobile, wearable, desktop)"""
        self.config.platform = platform
        logger.info(f"Platform set to: {platform}")
    
    def get_config(self) -> Dict[str, Any]:
        """Get current SDK configuration"""
        return self.config.to_dict()
    
    def update_config(self, updates: Dict[str, Any]):
        """Update SDK configuration"""
        for key, value in updates.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
                logger.info(f"Updated config: {key} = {value}")
    
    def shutdown(self):
        """Shutdown and cleanup SDK"""
        logger.info("Shutting down SDK...")
        
        if self.voice_handler:
            self.voice_handler.stop_listening()
        
        # Save any pending data
        if self.data_collector:
            self.data_collector._save_data()
        
        self._initialized = False
        logger.info("SDK shutdown complete")

