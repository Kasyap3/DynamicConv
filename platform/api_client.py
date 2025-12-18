"""
API Client module - Handles API communication for the SDK
"""
import logging
import requests
from typing import Dict, Any, Optional, List
from datetime import datetime

from config import SDKConfig
from utils import get_timestamp

logger = logging.getLogger(__name__)

class APIClient:
    """Handles API communication"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.base_url = "https://api.dynamicconv.com"  # Placeholder
        self.api_key = config.openai_api_key  # Using OpenAI key as example
        self.session = requests.Session()
        self._setup_session()
    
    def _setup_session(self):
        """Setup HTTP session with headers"""
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "DynamicConversationSDK/1.0"
        })
        
        if self.api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {self.api_key}"
            })
    
    def send_chat_request(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """Send a chat request to the API"""
        logger.info("Sending chat request to API...")
        
        payload = {
            "message": message,
            "context": context or {},
            "timestamp": get_timestamp()
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/chat",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error sending chat request: {e}")
            return None
    
    def sync_health_data(self, health_data: Dict[str, Any]) -> bool:
        """Sync health data to the API"""
        logger.info("Syncing health data to API...")
        
        payload = {
            "health_data": health_data,
            "timestamp": get_timestamp()
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/health/sync",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error syncing health data: {e}")
            return False
    
    def upload_knowledge(self, knowledge: Dict[str, Any]) -> bool:
        """Upload knowledge to the API"""
        logger.info("Uploading knowledge to API...")
        
        payload = {
            "knowledge": knowledge,
            "timestamp": get_timestamp()
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/knowledge/upload",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error uploading knowledge: {e}")
            return False
    
    def get_calendar_events(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Optional[List[Dict[str, Any]]]:
        """Get calendar events from API"""
        logger.info("Fetching calendar events from API...")
        
        params = {}
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        
        try:
            response = self.session.get(
                f"{self.base_url}/calendar/events",
                params=params,
                timeout=30
            )
            response.raise_for_status()
            return response.json().get("events", [])
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching calendar events: {e}")
            return None
    
    def create_calendar_event(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a calendar event via API"""
        logger.info("Creating calendar event via API...")
        
        payload = {
            "event": event,
            "timestamp": get_timestamp()
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/calendar/events",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating calendar event: {e}")
            return None
    
    def check_connection(self) -> bool:
        """Check API connection"""
        try:
            response = self.session.get(
                f"{self.base_url}/health",
                timeout=5
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def set_base_url(self, url: str):
        """Set the base API URL"""
        self.base_url = url.rstrip('/')
        logger.info(f"API base URL set to: {self.base_url}")
    
    def set_api_key(self, api_key: str):
        """Set the API key"""
        self.api_key = api_key
        self._setup_session()
        logger.info("API key updated")

