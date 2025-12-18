"""
Health Tracker module - Tracks health-related data
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

from config import SDKConfig
from utils import save_json, load_json, get_timestamp

logger = logging.getLogger(__name__)

class HealthTracker:
    """Tracks health data from various sources"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.health_file = config.data_dir / "health_data.json"
        self.health_data: Dict[str, Any] = {}
        self._load_health_data()
    
    def _load_health_data(self):
        """Load health data from storage"""
        data = load_json(self.health_file)
        if data:
            self.health_data = data
        else:
            self.health_data = {
                "vitals": {},
                "activities": [],
                "sleep": [],
                "nutrition": [],
                "last_updated": None
            }
    
    def _save_health_data(self):
        """Save health data to storage"""
        self.health_data["last_updated"] = get_timestamp()
        save_json(self.health_file, self.health_data)
    
    def get_current_health(self) -> Dict[str, Any]:
        """Get current health status"""
        vitals = self.health_data.get("vitals", {})
        recent_activities = self.get_recent_activities(days=1)
        
        # Calculate derived metrics
        stress_level = self._calculate_stress_level()
        sleep_quality = self._calculate_sleep_quality()
        activity_level = self._calculate_activity_level()
        
        return {
            "vitals": vitals,
            "stress_level": stress_level,
            "sleep_quality": sleep_quality,
            "activity_level": activity_level,
            "last_updated": self.health_data.get("last_updated")
        }
    
    def record_vitals(
        self,
        heart_rate: Optional[int] = None,
        blood_pressure: Optional[Dict[str, int]] = None,
        temperature: Optional[float] = None,
        oxygen_saturation: Optional[float] = None
    ):
        """Record vital signs"""
        logger.info("Recording vitals...")
        
        vitals = self.health_data.get("vitals", {})
        
        if heart_rate is not None:
            vitals["heart_rate"] = heart_rate
            vitals["heart_rate_timestamp"] = get_timestamp()
        
        if blood_pressure is not None:
            vitals["blood_pressure"] = blood_pressure
            vitals["blood_pressure_timestamp"] = get_timestamp()
        
        if temperature is not None:
            vitals["temperature"] = temperature
            vitals["temperature_timestamp"] = get_timestamp()
        
        if oxygen_saturation is not None:
            vitals["oxygen_saturation"] = oxygen_saturation
            vitals["oxygen_saturation_timestamp"] = get_timestamp()
        
        self.health_data["vitals"] = vitals
        self._save_health_data()
    
    def record_activity(
        self,
        activity_type: str,
        duration_minutes: int,
        calories: Optional[int] = None,
        distance: Optional[float] = None,
        intensity: Optional[str] = None
    ):
        """Record a physical activity"""
        logger.info(f"Recording activity: {activity_type}")
        
        activity = {
            "type": activity_type,
            "duration_minutes": duration_minutes,
            "calories": calories,
            "distance": distance,
            "intensity": intensity or "moderate",
            "timestamp": get_timestamp()
        }
        
        self.health_data.setdefault("activities", []).append(activity)
        # Keep only recent activities
        self.health_data["activities"] = self.health_data["activities"][-500:]
        self._save_health_data()
    
    def record_sleep(
        self,
        start_time: datetime,
        end_time: datetime,
        quality: Optional[float] = None,
        deep_sleep_minutes: Optional[int] = None,
        rem_sleep_minutes: Optional[int] = None
    ):
        """Record sleep data"""
        logger.info("Recording sleep data...")
        
        duration_minutes = int((end_time - start_time).total_seconds() / 60)
        
        sleep_entry = {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_minutes": duration_minutes,
            "quality": quality or self._estimate_sleep_quality(duration_minutes),
            "deep_sleep_minutes": deep_sleep_minutes,
            "rem_sleep_minutes": rem_sleep_minutes,
            "timestamp": get_timestamp()
        }
        
        self.health_data.setdefault("sleep", []).append(sleep_entry)
        # Keep only recent sleep entries
        self.health_data["sleep"] = self.health_data["sleep"][-100:]
        self._save_health_data()
    
    def record_nutrition(
        self,
        meal_type: str,
        calories: int,
        nutrients: Optional[Dict[str, float]] = None
    ):
        """Record nutrition data"""
        logger.info(f"Recording nutrition: {meal_type}")
        
        nutrition_entry = {
            "meal_type": meal_type,
            "calories": calories,
            "nutrients": nutrients or {},
            "timestamp": get_timestamp()
        }
        
        self.health_data.setdefault("nutrition", []).append(nutrition_entry)
        # Keep only recent nutrition entries
        self.health_data["nutrition"] = self.health_data["nutrition"][-200:]
        self._save_health_data()
    
    def get_recent_activities(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get recent activities"""
        cutoff = datetime.now() - timedelta(days=days)
        activities = self.health_data.get("activities", [])
        
        recent = []
        for activity in activities:
            timestamp = activity.get("timestamp")
            if timestamp:
                dt = datetime.fromisoformat(timestamp) if isinstance(timestamp, str) else timestamp
                if dt >= cutoff:
                    recent.append(activity)
        
        return recent
    
    def _calculate_stress_level(self) -> float:
        """Calculate stress level from health data (0.0 to 1.0)"""
        vitals = self.health_data.get("vitals", {})
        heart_rate = vitals.get("heart_rate", 70)
        
        # Simple stress calculation based on heart rate
        # Normal resting HR: 60-100 bpm
        if heart_rate < 60:
            stress = 0.3
        elif heart_rate <= 100:
            stress = 0.5
        elif heart_rate <= 120:
            stress = 0.7
        else:
            stress = 0.9
        
        return min(1.0, max(0.0, stress))
    
    def _calculate_sleep_quality(self) -> float:
        """Calculate average sleep quality (0.0 to 1.0)"""
        sleep_entries = self.health_data.get("sleep", [])
        if not sleep_entries:
            return 0.5  # Default
        
        recent_sleep = sleep_entries[-7:]  # Last 7 nights
        qualities = [s.get("quality", 0.5) for s in recent_sleep if s.get("quality")]
        
        if not qualities:
            return 0.5
        
        return sum(qualities) / len(qualities)
    
    def _calculate_activity_level(self) -> float:
        """Calculate activity level (0.0 to 1.0)"""
        recent_activities = self.get_recent_activities(days=7)
        if not recent_activities:
            return 0.3  # Low activity
        
        total_minutes = sum(a.get("duration_minutes", 0) for a in recent_activities)
        # Normalize: 150 minutes/week is moderate activity
        activity_level = min(1.0, total_minutes / 150.0)
        return activity_level
    
    def _estimate_sleep_quality(self, duration_minutes: int) -> float:
        """Estimate sleep quality based on duration"""
        # Optimal sleep: 7-9 hours
        optimal_min = 7 * 60
        optimal_max = 9 * 60
        
        if optimal_min <= duration_minutes <= optimal_max:
            return 0.9
        elif 6 * 60 <= duration_minutes < optimal_min or optimal_max < duration_minutes <= 10 * 60:
            return 0.7
        elif duration_minutes < 6 * 60:
            return 0.4
        else:
            return 0.6

