"""
Health Analyzer module - Analyzes health data and provides insights
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

from config import SDKConfig
from health.health_tracker import HealthTracker

logger = logging.getLogger(__name__)

class HealthAnalyzer:
    """Analyzes health data and provides insights"""
    
    def __init__(self, config: SDKConfig, health_tracker: HealthTracker):
        self.config = config
        self.health_tracker = health_tracker
    
    def analyze_health_trends(self, days: int = 30) -> Dict[str, Any]:
        """Analyze health trends over time"""
        logger.info(f"Analyzing health trends for last {days} days...")
        
        current_health = self.health_tracker.get_current_health()
        activities = self.health_tracker.get_recent_activities(days=days)
        sleep_data = self.health_tracker.health_data.get("sleep", [])
        
        # Analyze trends
        activity_trend = self._analyze_activity_trend(activities)
        sleep_trend = self._analyze_sleep_trend(sleep_data, days)
        stress_trend = self._analyze_stress_trend(current_health)
        
        return {
            "activity_trend": activity_trend,
            "sleep_trend": sleep_trend,
            "stress_trend": stress_trend,
            "overall_health_score": self._calculate_overall_score(
                activity_trend, sleep_trend, stress_trend
            ),
            "recommendations": self._generate_recommendations(
                activity_trend, sleep_trend, stress_trend
            )
        }
    
    def _analyze_activity_trend(self, activities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze activity trends"""
        if not activities:
            return {
                "trend": "no_data",
                "average_minutes_per_week": 0,
                "change": 0.0
            }
        
        # Group by week
        weekly_totals = {}
        for activity in activities:
            timestamp = datetime.fromisoformat(activity.get("timestamp", datetime.now().isoformat()))
            week_key = timestamp.strftime("%Y-W%W")
            weekly_totals[week_key] = weekly_totals.get(week_key, 0) + activity.get("duration_minutes", 0)
        
        weeks = sorted(weekly_totals.keys())
        if len(weeks) < 2:
            return {
                "trend": "stable",
                "average_minutes_per_week": sum(weekly_totals.values()) / max(1, len(weeks)),
                "change": 0.0
            }
        
        recent_avg = weekly_totals[weeks[-1]]
        previous_avg = weekly_totals[weeks[-2]] if len(weeks) >= 2 else recent_avg
        
        change = (recent_avg - previous_avg) / max(1, previous_avg)
        
        if change > 0.1:
            trend = "increasing"
        elif change < -0.1:
            trend = "decreasing"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "average_minutes_per_week": sum(weekly_totals.values()) / len(weeks),
            "change": change
        }
    
    def _analyze_sleep_trend(self, sleep_data: List[Dict[str, Any]], days: int) -> Dict[str, Any]:
        """Analyze sleep trends"""
        cutoff = datetime.now() - timedelta(days=days)
        recent_sleep = [
            s for s in sleep_data
            if datetime.fromisoformat(s.get("start_time", "2000-01-01")) >= cutoff
        ]
        
        if not recent_sleep:
            return {
                "trend": "no_data",
                "average_duration_hours": 0,
                "average_quality": 0.0
            }
        
        durations = [s.get("duration_minutes", 0) / 60 for s in recent_sleep]
        qualities = [s.get("quality", 0.5) for s in recent_sleep if s.get("quality")]
        
        return {
            "trend": "stable",  # Simplified
            "average_duration_hours": sum(durations) / len(durations),
            "average_quality": sum(qualities) / len(qualities) if qualities else 0.5
        }
    
    def _analyze_stress_trend(self, current_health: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze stress trends"""
        stress_level = current_health.get("stress_level", 0.5)
        
        if stress_level > 0.7:
            level = "high"
        elif stress_level > 0.4:
            level = "moderate"
        else:
            level = "low"
        
        return {
            "current_level": level,
            "score": stress_level,
            "recommendation": "rest" if stress_level > 0.7 else "maintain"
        }
    
    def _calculate_overall_score(
        self,
        activity_trend: Dict[str, Any],
        sleep_trend: Dict[str, Any],
        stress_trend: Dict[str, Any]
    ) -> float:
        """Calculate overall health score (0.0 to 1.0)"""
        activity_score = min(1.0, activity_trend.get("average_minutes_per_week", 0) / 150.0)
        sleep_score = sleep_trend.get("average_quality", 0.5)
        stress_score = 1.0 - stress_trend.get("score", 0.5)
        
        # Weighted average
        overall = (activity_score * 0.3 + sleep_score * 0.4 + stress_score * 0.3)
        return max(0.0, min(1.0, overall))
    
    def _generate_recommendations(
        self,
        activity_trend: Dict[str, Any],
        sleep_trend: Dict[str, Any],
        stress_trend: Dict[str, Any]
    ) -> List[str]:
        """Generate health recommendations"""
        recommendations = []
        
        # Activity recommendations
        if activity_trend.get("average_minutes_per_week", 0) < 150:
            recommendations.append("Try to get at least 150 minutes of moderate activity per week")
        
        # Sleep recommendations
        avg_sleep = sleep_trend.get("average_duration_hours", 8)
        if avg_sleep < 7:
            recommendations.append("Aim for 7-9 hours of sleep per night")
        elif avg_sleep > 9:
            recommendations.append("Consider if you're getting too much sleep")
        
        # Stress recommendations
        if stress_trend.get("score", 0.5) > 0.7:
            recommendations.append("High stress detected - consider relaxation techniques or breaks")
        
        if not recommendations:
            recommendations.append("Keep up the good work with your health habits!")
        
        return recommendations
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get a summary of current health status"""
        current_health = self.health_tracker.get_current_health()
        trends = self.analyze_health_trends(days=7)
        
        return {
            "current_status": current_health,
            "trends": trends,
            "timestamp": datetime.now().isoformat()
        }

