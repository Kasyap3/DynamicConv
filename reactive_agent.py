"""
Reactive Agent module - Agent that reacts to events and triggers
"""
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum

from config import SDKConfig
from utils import save_json, load_json, get_timestamp

logger = logging.getLogger(__name__)

class EventType(Enum):
    """Types of events the agent can react to"""
    HEALTH_ALERT = "health_alert"
    MOOD_CHANGE = "mood_change"
    CALENDAR_REMINDER = "calendar_reminder"
    ACTIVITY_MILESTONE = "activity_milestone"
    USER_INPUT = "user_input"
    TIME_BASED = "time_based"
    PATTERN_DETECTED = "pattern_detected"
    EXTERNAL_EVENT = "external_event"

class ReactionPriority(Enum):
    """Priority levels for reactions"""
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

class ReactiveAgent:
    """Agent that reacts to events and triggers actions"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.reactions_file = config.data_dir / "reactive_agent.json"
        self.event_handlers: Dict[EventType, List[Dict[str, Any]]] = {}
        self.event_history: List[Dict[str, Any]] = []
        self.scheduled_reactions: List[Dict[str, Any]] = []
        self._load_reactions()
        self._setup_default_handlers()
    
    def _load_reactions(self):
        """Load reaction configuration from storage"""
        data = load_json(self.reactions_file)
        if data:
            # Convert string keys back to EventType
            handlers = {}
            for key, handlers_list in data.get("event_handlers", {}).items():
                try:
                    event_type = EventType(key)
                    handlers[event_type] = handlers_list
                except ValueError:
                    continue
            self.event_handlers = handlers
            self.event_history = data.get("event_history", [])
            self.scheduled_reactions = data.get("scheduled_reactions", [])
    
    def _save_reactions(self):
        """Save reaction configuration to storage"""
        data = {
            "event_handlers": {
                event_type.value: handlers
                for event_type, handlers in self.event_handlers.items()
            },
            "event_history": self.event_history[-1000:],  # Keep last 1000 events
            "scheduled_reactions": self.scheduled_reactions,
            "last_updated": get_timestamp()
        }
        save_json(self.reactions_file, data)
    
    def _setup_default_handlers(self):
        """Setup default event handlers"""
        # Health alert handler
        self.register_handler(
            EventType.HEALTH_ALERT,
            self._handle_health_alert,
            priority=ReactionPriority.CRITICAL
        )
        
        # Mood change handler
        self.register_handler(
            EventType.MOOD_CHANGE,
            self._handle_mood_change,
            priority=ReactionPriority.HIGH
        )
        
        # Calendar reminder handler
        self.register_handler(
            EventType.CALENDAR_REMINDER,
            self._handle_calendar_reminder,
            priority=ReactionPriority.MEDIUM
        )
    
    def register_handler(
        self,
        event_type: EventType,
        handler: Callable,
        priority: ReactionPriority = ReactionPriority.MEDIUM,
        condition: Optional[Callable] = None
    ):
        """Register an event handler"""
        logger.info(f"Registering handler for {event_type.value}")
        
        handler_config = {
            "handler": handler.__name__ if hasattr(handler, "__name__") else str(handler),
            "priority": priority.value,
            "condition": condition.__name__ if condition and hasattr(condition, "__name__") else None,
            "registered_at": get_timestamp()
        }
        
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        
        self.event_handlers[event_type].append(handler_config)
        self._save_reactions()
    
    def trigger_event(
        self,
        event_type: EventType,
        event_data: Dict[str, Any],
        source: Optional[str] = None
    ):
        """Trigger an event and execute handlers"""
        logger.info(f"Triggering event: {event_type.value}")
        
        event = {
            "type": event_type.value,
            "data": event_data,
            "source": source or "system",
            "timestamp": get_timestamp()
        }
        
        self.event_history.append(event)
        
        # Get handlers for this event type
        handlers = self.event_handlers.get(event_type, [])
        
        # Sort by priority
        handlers.sort(key=lambda h: h.get("priority", ReactionPriority.MEDIUM.value))
        
        # Execute handlers
        reactions = []
        for handler_config in handlers:
            try:
                handler_name = handler_config.get("handler")
                # In production, would call actual handler function
                reaction = {
                    "handler": handler_name,
                    "event": event,
                    "executed_at": get_timestamp(),
                    "status": "success"
                }
                reactions.append(reaction)
            except Exception as e:
                logger.error(f"Error executing handler {handler_name}: {e}")
                reactions.append({
                    "handler": handler_name,
                    "event": event,
                    "executed_at": get_timestamp(),
                    "status": "error",
                    "error": str(e)
                })
        
        self._save_reactions()
        return reactions
    
    def _handle_health_alert(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle health alert events"""
        logger.info("Handling health alert...")
        alert_data = event.get("data", {})
        
        # Determine appropriate response based on alert
        severity = alert_data.get("severity", "medium")
        
        if severity == "critical":
            return {
                "action": "immediate_notification",
                "message": "Critical health alert detected. Please check your health status.",
                "priority": ReactionPriority.CRITICAL.value
            }
        elif severity == "high":
            return {
                "action": "notification",
                "message": "Health alert: " + alert_data.get("message", "Please take care."),
                "priority": ReactionPriority.HIGH.value
            }
        
        return {"action": "log", "message": "Health alert logged"}
    
    def _handle_mood_change(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle mood change events"""
        logger.info("Handling mood change...")
        mood_data = event.get("data", {})
        
        mood = mood_data.get("mood", "neutral")
        previous_mood = mood_data.get("previous_mood", "neutral")
        
        # React to significant mood changes
        if mood in ["very_sad", "sad"] and previous_mood not in ["very_sad", "sad"]:
            return {
                "action": "proactive_support",
                "message": "I noticed your mood has changed. I'm here to help if you need anything.",
                "priority": ReactionPriority.HIGH.value
            }
        
        return {"action": "log", "message": "Mood change logged"}
    
    def _handle_calendar_reminder(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle calendar reminder events"""
        logger.info("Handling calendar reminder...")
        reminder_data = event.get("data", {})
        
        event_title = reminder_data.get("title", "Event")
        minutes_until = reminder_data.get("minutes_until", 0)
        
        if minutes_until <= 15:
            return {
                "action": "reminder",
                "message": f"Reminder: {event_title} in {minutes_until} minutes",
                "priority": ReactionPriority.MEDIUM.value
            }
        
        return {"action": "log", "message": "Calendar reminder logged"}
    
    def schedule_reaction(
        self,
        reaction_type: str,
        scheduled_time: datetime,
        reaction_data: Dict[str, Any]
    ):
        """Schedule a reaction for a future time"""
        logger.info(f"Scheduling reaction: {reaction_type} at {scheduled_time}")
        
        scheduled = {
            "id": f"reaction_{len(self.scheduled_reactions)}_{get_timestamp()}",
            "type": reaction_type,
            "scheduled_time": scheduled_time.isoformat(),
            "data": reaction_data,
            "created_at": get_timestamp(),
            "executed": False
        }
        
        self.scheduled_reactions.append(scheduled)
        self._save_reactions()
        return scheduled["id"]
    
    def check_scheduled_reactions(self):
        """Check and execute scheduled reactions"""
        now = datetime.now()
        executed = []
        
        for reaction in self.scheduled_reactions:
            if reaction.get("executed", False):
                continue
            
            scheduled_time = datetime.fromisoformat(reaction.get("scheduled_time", "2000-01-01"))
            if now >= scheduled_time:
                logger.info(f"Executing scheduled reaction: {reaction['id']}")
                
                # Execute reaction
                event_type = EventType(reaction.get("type", "TIME_BASED"))
                self.trigger_event(event_type, reaction.get("data", {}), source="scheduled")
                
                reaction["executed"] = True
                reaction["executed_at"] = get_timestamp()
                executed.append(reaction["id"])
        
        # Remove old executed reactions
        self.scheduled_reactions = [
            r for r in self.scheduled_reactions
            if not r.get("executed", False) or datetime.fromisoformat(r.get("executed_at", "2000-01-01")) > now - timedelta(days=7)
        ]
        
        if executed:
            self._save_reactions()
        
        return executed
    
    def get_reaction_statistics(self) -> Dict[str, Any]:
        """Get statistics about reactions"""
        event_counts = {}
        for event in self.event_history:
            event_type = event.get("type", "unknown")
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        return {
            "total_events": len(self.event_history),
            "event_type_counts": event_counts,
            "registered_handlers": sum(len(handlers) for handlers in self.event_handlers.values()),
            "scheduled_reactions": len([r for r in self.scheduled_reactions if not r.get("executed", False)])
        }

