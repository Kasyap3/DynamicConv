"""
Data Collector module - Collects information from various sources
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path

from config import SDKConfig
from utils import save_json, load_json, get_timestamp
from health.health_tracker import HealthTracker
from knowledge.knowledge_base import KnowledgeBase

logger = logging.getLogger(__name__)

class DataCollector:
    """Collects data from health, activity, history, mood, and knowledge sources"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.health_tracker = HealthTracker(config)
        self.knowledge_base = KnowledgeBase(config)
        self.data_file = config.data_dir / "collected_data.json"
        self._load_data()
    
    def _load_data(self):
        """Load collected data from storage"""
        data = load_json(self.data_file)
        if data:
            self.collected_data = data
        else:
            self.collected_data = {
                "health": {},
                "activity": [],
                "history": [],
                "mood": [],
                "knowledge": {},
                "last_updated": None
            }
    
    def _save_data(self):
        """Save collected data to storage"""
        self.collected_data["last_updated"] = get_timestamp()
        save_json(self.data_file, self.collected_data)
    
    def collect_health_data(self) -> Dict[str, Any]:
        """Collect health-related data"""
        logger.info("Collecting health data...")
        health_data = self.health_tracker.get_current_health()
        
        self.collected_data["health"] = {
            **self.collected_data.get("health", {}),
            **health_data,
            "timestamp": get_timestamp()
        }
        self._save_data()
        return health_data
    
    def collect_activity_data(self) -> List[Dict[str, Any]]:
        """Collect activity data"""
        logger.info("Collecting activity data...")
        activities = self.health_tracker.get_recent_activities(days=7)
        
        for activity in activities:
            activity["collected_at"] = get_timestamp()
            if activity not in self.collected_data["activity"]:
                self.collected_data["activity"].append(activity)
        
        # Keep only recent activities
        self.collected_data["activity"] = self.collected_data["activity"][-100:]
        self._save_data()
        return activities
    
    def collect_mood_data(self, mood_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Collect mood data"""
        logger.info("Collecting mood data...")
        
        if mood_data is None:
            # Infer mood from recent activities and health
            mood_data = self._infer_mood()
        
        mood_entry = {
            **mood_data,
            "timestamp": get_timestamp()
        }
        
        self.collected_data["mood"].append(mood_entry)
        # Keep only recent mood entries
        self.collected_data["mood"] = self.collected_data["mood"][-100:]
        self._save_data()
        return mood_entry
    
    def _infer_mood(self) -> Dict[str, Any]:
        """Infer mood from collected data"""
        recent_activities = self.collected_data.get("activity", [])[-10:]
        health = self.collected_data.get("health", {})
        
        # Simple mood inference
        mood_score = 0.5  # neutral
        if health.get("stress_level", 0) > 0.7:
            mood_score -= 0.3
        if health.get("sleep_quality", 0) < 0.5:
            mood_score -= 0.2
        
        mood_labels = ["very_sad", "sad", "neutral", "happy", "very_happy"]
        mood_index = min(4, max(0, int((mood_score + 1) * 2)))
        
        return {
            "mood": mood_labels[mood_index],
            "score": mood_score,
            "confidence": 0.7
        }
    
    def collect_history(self, interaction: Dict[str, Any]):
        """Collect interaction history"""
        logger.info("Collecting interaction history...")
        
        history_entry = {
            **interaction,
            "timestamp": get_timestamp()
        }
        
        self.collected_data["history"].append(history_entry)
        # Keep only recent history
        self.collected_data["history"] = self.collected_data["history"][-self.config.max_conversation_history:]
        self._save_data()
    
    def collect_knowledge(self, knowledge: Dict[str, Any]):
        """Collect and store knowledge about the user"""
        logger.info("Collecting knowledge...")
        
        self.collected_data["knowledge"] = {
            **self.collected_data.get("knowledge", {}),
            **knowledge,
            "last_updated": get_timestamp()
        }
        self._save_data()
        self.knowledge_base.add_knowledge(knowledge)
    
    def get_all_data(self) -> Dict[str, Any]:
        """Get all collected data"""
        return self.collected_data.copy()
    
    def get_recent_context(self, hours: int = 24) -> Dict[str, Any]:
        """Get recent context for conversation"""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        recent_activity = [
            a for a in self.collected_data.get("activity", [])
            if datetime.fromisoformat(a.get("timestamp", "2000-01-01")) >= cutoff
        ]
        
        recent_mood = [
            m for m in self.collected_data.get("mood", [])
            if datetime.fromisoformat(m.get("timestamp", "2000-01-01")) >= cutoff
        ]
        
        current_health = self.collected_data.get("health", {})
        recent_history = [
            h for h in self.collected_data.get("history", [])
            if datetime.fromisoformat(h.get("timestamp", "2000-01-01")) >= cutoff
        ]
        
        return {
            "recent_activity": recent_activity[-10:],
            "recent_mood": recent_mood[-5:],
            "current_health": current_health,
            "recent_history": recent_history[-10:],
            "knowledge": self.collected_data.get("knowledge", {})
        }
    
    def sync_all_data(self):
        """Sync all data from various sources"""
        logger.info("Syncing all data sources...")
        self.collect_health_data()
        self.collect_activity_data()
        self.collect_mood_data()
        logger.info("Data sync completed")

