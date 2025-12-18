"""
Calendar Manager module - Handles calendar scheduling and management
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from enum import Enum

from config import SDKConfig
from utils import save_json, load_json, get_timestamp

logger = logging.getLogger(__name__)

class CalendarProvider(Enum):
    """Calendar providers"""
    GOOGLE = "google"
    APPLE = "apple"
    OUTLOOK = "outlook"
    LOCAL = "local"

class CalendarManager:
    """Manages calendar events and scheduling"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.provider = CalendarProvider(config.calendar_provider)
        self.calendar_file = config.data_dir / "calendar.json"
        self.events: List[Dict[str, Any]] = []
        self._load_calendar()
    
    def _load_calendar(self):
        """Load calendar events from storage"""
        data = load_json(self.calendar_file)
        if data and "events" in data:
            self.events = data["events"]
        else:
            self.events = []
    
    def _save_calendar(self):
        """Save calendar events to storage"""
        data = {
            "events": self.events,
            "last_updated": get_timestamp(),
            "provider": self.provider.value
        }
        save_json(self.calendar_file, data)
    
    def create_event(
        self,
        title: str,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        description: Optional[str] = None,
        location: Optional[str] = None,
        reminders: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """Create a new calendar event"""
        logger.info(f"Creating event: {title}")
        
        if end_time is None:
            end_time = start_time + timedelta(hours=1)
        
        if reminders is None:
            reminders = [15, 60]  # 15 minutes and 1 hour before
        
        event = {
            "id": f"event_{len(self.events)}_{get_timestamp()}",
            "title": title,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "description": description or "",
            "location": location or "",
            "reminders": reminders,
            "created_at": get_timestamp(),
            "status": "scheduled"
        }
        
        self.events.append(event)
        self._save_calendar()
        
        # Sync with provider if configured
        if self.provider != CalendarProvider.LOCAL:
            self._sync_event_to_provider(event)
        
        return event
    
    def get_events(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """Get events in a date range"""
        if start_date is None:
            start_date = datetime.now()
        if end_date is None:
            end_date = start_date + timedelta(days=7)
        
        filtered_events = []
        for event in self.events:
            event_start = datetime.fromisoformat(event["start_time"])
            if start_date <= event_start <= end_date:
                filtered_events.append(event)
        
        return sorted(filtered_events, key=lambda x: x["start_time"])
    
    def get_upcoming_events(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get upcoming events in the next N hours"""
        now = datetime.now()
        cutoff = now + timedelta(hours=hours)
        
        upcoming = []
        for event in self.events:
            event_start = datetime.fromisoformat(event["start_time"])
            if now <= event_start <= cutoff and event.get("status") == "scheduled":
                upcoming.append(event)
        
        return sorted(upcoming, key=lambda x: x["start_time"])
    
    def update_event(self, event_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update an existing event"""
        logger.info(f"Updating event: {event_id}")
        
        for i, event in enumerate(self.events):
            if event["id"] == event_id:
                self.events[i].update(updates)
                self.events[i]["updated_at"] = get_timestamp()
                self._save_calendar()
                
                # Sync with provider
                if self.provider != CalendarProvider.LOCAL:
                    self._sync_event_to_provider(self.events[i])
                
                return self.events[i]
        
        return None
    
    def delete_event(self, event_id: str) -> bool:
        """Delete an event"""
        logger.info(f"Deleting event: {event_id}")
        
        for i, event in enumerate(self.events):
            if event["id"] == event_id:
                # Mark as deleted or remove
                if self.provider != CalendarProvider.LOCAL:
                    self._delete_event_from_provider(event_id)
                
                self.events.pop(i)
                self._save_calendar()
                return True
        
        return False
    
    def suggest_time_slot(
        self,
        duration_minutes: int,
        preferred_time: Optional[datetime] = None,
        days_ahead: int = 7
    ) -> Optional[Dict[str, Any]]:
        """Suggest an available time slot"""
        logger.info(f"Suggesting time slot for {duration_minutes} minutes")
        
        if preferred_time is None:
            preferred_time = datetime.now() + timedelta(hours=2)
        
        end_date = preferred_time + timedelta(days=days_ahead)
        existing_events = self.get_events(preferred_time, end_date)
        
        # Find gaps in schedule
        current_time = max(preferred_time, datetime.now())
        duration = timedelta(minutes=duration_minutes)
        
        while current_time < end_date:
            slot_end = current_time + duration
            
            # Check if this slot conflicts with existing events
            conflict = False
            for event in existing_events:
                event_start = datetime.fromisoformat(event["start_time"])
                event_end = datetime.fromisoformat(event["end_time"])
                
                if not (slot_end <= event_start or current_time >= event_end):
                    conflict = True
                    current_time = event_end
                    break
            
            if not conflict:
                return {
                    "start_time": current_time.isoformat(),
                    "end_time": slot_end.isoformat(),
                    "duration_minutes": duration_minutes
                }
            
            # Move to next hour
            current_time += timedelta(hours=1)
        
        return None
    
    def _sync_event_to_provider(self, event: Dict[str, Any]):
        """Sync event to external calendar provider"""
        # Placeholder for actual provider integration
        logger.info(f"Syncing event to {self.provider.value}: {event['title']}")
        # In real implementation, would use Google Calendar API, Apple Calendar API, etc.
    
    def _delete_event_from_provider(self, event_id: str):
        """Delete event from external calendar provider"""
        logger.info(f"Deleting event from {self.provider.value}: {event_id}")
        # In real implementation, would use provider API
    
    def sync_from_provider(self):
        """Sync events from external calendar provider"""
        logger.info(f"Syncing events from {self.provider.value}")
        # In real implementation, would fetch events from provider
        # For now, just log
        pass

