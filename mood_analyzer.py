"""
Mood Analyzer module - Analyzes user mood from various data sources
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from enum import Enum

from config import SDKConfig
from utils import calculate_sentiment_score

logger = logging.getLogger(__name__)

class MoodState(Enum):
    """Mood states"""
    VERY_SAD = "very_sad"
    SAD = "sad"
    NEUTRAL = "neutral"
    HAPPY = "happy"
    VERY_HAPPY = "very_happy"
    STRESSED = "stressed"
    ANXIOUS = "anxious"
    EXCITED = "excited"
    TIRED = "tired"
    ENERGETIC = "energetic"

class MoodAnalyzer:
    """Analyzes user mood from collected data"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.mood_history: List[Dict[str, Any]] = []
    
    def analyze_mood(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze mood from collected data"""
        logger.info("Analyzing mood...")
        
        # Extract relevant data
        health_data = data.get("current_health", {})
        recent_activity = data.get("recent_activity", [])
        recent_mood = data.get("recent_mood", [])
        recent_history = data.get("recent_history", [])
        
        # Calculate mood factors
        stress_factor = health_data.get("stress_level", 0.5)
        sleep_quality = health_data.get("sleep_quality", 0.5)
        activity_level = health_data.get("activity_level", 0.5)
        
        # Analyze text sentiment from recent interactions
        text_sentiment = self._analyze_text_sentiment(recent_history)
        
        # Calculate overall mood score
        mood_score = self._calculate_mood_score(
            stress_factor, sleep_quality, activity_level, text_sentiment
        )
        
        # Determine mood state
        mood_state = self._determine_mood_state(mood_score, stress_factor, sleep_quality)
        
        # Calculate confidence
        confidence = self._calculate_confidence(recent_mood, mood_score)
        
        mood_analysis = {
            "mood": mood_state.value if isinstance(mood_state, MoodState) else mood_state,
            "score": mood_score,
            "confidence": confidence,
            "factors": {
                "stress": stress_factor,
                "sleep": sleep_quality,
                "activity": activity_level,
                "sentiment": text_sentiment
            },
            "timestamp": datetime.now().isoformat()
        }
        
        self.mood_history.append(mood_analysis)
        # Keep only recent mood analyses
        self.mood_history = self.mood_history[-100:]
        
        return mood_analysis
    
    def _analyze_text_sentiment(self, history: List[Dict[str, Any]]) -> float:
        """Analyze sentiment from conversation history"""
        if not history:
            return 0.0
        
        sentiments = []
        for entry in history[-10:]:  # Last 10 interactions
            text = entry.get("user_input", "") or entry.get("text", "")
            if text:
                sentiment = calculate_sentiment_score(text)
                sentiments.append(sentiment)
        
        if not sentiments:
            return 0.0
        
        return sum(sentiments) / len(sentiments)
    
    def _calculate_mood_score(
        self, 
        stress: float, 
        sleep: float, 
        activity: float, 
        sentiment: float
    ) -> float:
        """Calculate overall mood score from -1 to 1"""
        # Normalize factors
        stress_impact = (1 - stress) * 0.3  # Lower stress = better mood
        sleep_impact = sleep * 0.3  # Better sleep = better mood
        activity_impact = activity * 0.2  # More activity = better mood
        sentiment_impact = sentiment * 0.2  # Positive sentiment = better mood
        
        mood_score = stress_impact + sleep_impact + activity_impact + sentiment_impact - 0.5
        return max(-1.0, min(1.0, mood_score))
    
    def _determine_mood_state(
        self, 
        mood_score: float, 
        stress: float, 
        sleep: float
    ) -> MoodState:
        """Determine mood state from score and factors"""
        # High stress overrides other factors
        if stress > 0.8:
            return MoodState.STRESSED
        if stress > 0.6:
            return MoodState.ANXIOUS
        
        # Low sleep quality
        if sleep < 0.3:
            return MoodState.TIRED
        
        # High activity and positive mood
        if mood_score > 0.6:
            return MoodState.EXCITED if mood_score > 0.8 else MoodState.HAPPY
        
        # Low mood score
        if mood_score < -0.6:
            return MoodState.VERY_SAD if mood_score < -0.8 else MoodState.SAD
        
        # Neutral range
        if -0.2 <= mood_score <= 0.2:
            return MoodState.NEUTRAL
        
        # Slightly positive
        if 0.2 < mood_score <= 0.6:
            return MoodState.HAPPY
        
        # Slightly negative
        return MoodState.SAD
    
    def _calculate_confidence(
        self, 
        recent_mood: List[Dict[str, Any]], 
        current_score: float
    ) -> float:
        """Calculate confidence in mood analysis"""
        if not recent_mood:
            return 0.5
        
        # Check consistency with recent mood
        recent_scores = [m.get("score", 0) for m in recent_mood[-5:]]
        if recent_scores:
            avg_recent = sum(recent_scores) / len(recent_scores)
            consistency = 1.0 - abs(current_score - avg_recent)
            return max(0.3, min(1.0, consistency))
        
        return 0.5
    
    def get_mood_trend(self, days: int = 7) -> Dict[str, Any]:
        """Get mood trend over the last N days"""
        cutoff = datetime.now() - timedelta(days=days)
        
        recent_moods = [
            m for m in self.mood_history
            if datetime.fromisoformat(m.get("timestamp", "2000-01-01")) >= cutoff
        ]
        
        if not recent_moods:
            return {
                "trend": "stable",
                "average_score": 0.0,
                "change": 0.0
            }
        
        scores = [m.get("score", 0) for m in recent_moods]
        avg_score = sum(scores) / len(scores)
        
        if len(scores) >= 2:
            change = scores[-1] - scores[0]
            if change > 0.2:
                trend = "improving"
            elif change < -0.2:
                trend = "declining"
            else:
                trend = "stable"
        else:
            trend = "stable"
            change = 0.0
        
        return {
            "trend": trend,
            "average_score": avg_score,
            "change": change,
            "data_points": len(recent_moods)
        }
    
    def get_current_mood(self) -> Optional[Dict[str, Any]]:
        """Get most recent mood analysis"""
        if self.mood_history:
            return self.mood_history[-1]
        return None

