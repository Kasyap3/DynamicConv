"""
Learning Engine module - Continuous learning from interactions and feedback
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict

from config import SDKConfig
from utils import save_json, load_json, get_timestamp

logger = logging.getLogger(__name__)

class LearningEngine:
    """Engine for continuous learning and adaptation"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.learning_file = config.data_dir / "learning_engine.json"
        self.patterns: Dict[str, Any] = {}
        self.user_preferences: Dict[str, Any] = {}
        self.interaction_patterns: List[Dict[str, Any]] = []
        self.adaptation_rules: List[Dict[str, Any]] = []
        self._load_learning_data()
    
    def _load_learning_data(self):
        """Load learning data from storage"""
        data = load_json(self.learning_file)
        if data:
            self.patterns = data.get("patterns", {})
            self.user_preferences = data.get("user_preferences", {})
            self.interaction_patterns = data.get("interaction_patterns", [])
            self.adaptation_rules = data.get("adaptation_rules", [])
    
    def _save_learning_data(self):
        """Save learning data to storage"""
        data = {
            "patterns": self.patterns,
            "user_preferences": self.user_preferences,
            "interaction_patterns": self.interaction_patterns,
            "adaptation_rules": self.adaptation_rules,
            "last_updated": get_timestamp()
        }
        save_json(self.learning_file, data)
    
    def learn_from_interaction(
        self,
        user_input: str,
        response: str,
        context: Dict[str, Any],
        outcome: Optional[Dict[str, Any]] = None
    ):
        """Learn from an interaction"""
        logger.info("Learning from interaction...")
        
        interaction = {
            "user_input": user_input,
            "response": response,
            "context": context,
            "outcome": outcome,
            "timestamp": get_timestamp()
        }
        
        self.interaction_patterns.append(interaction)
        # Keep only recent interactions
        self.interaction_patterns = self.interaction_patterns[-500:]
        
        # Extract patterns
        self._extract_patterns(interaction)
        
        # Update preferences
        self._update_preferences(interaction, outcome)
        
        self._save_learning_data()
    
    def _extract_patterns(self, interaction: Dict[str, Any]):
        """Extract patterns from interactions"""
        user_input = interaction.get("user_input", "").lower()
        context = interaction.get("context", {})
        mood = context.get("mood", {})
        
        # Extract time-based patterns
        hour = datetime.now().hour
        time_pattern_key = f"hour_{hour}"
        if time_pattern_key not in self.patterns:
            self.patterns[time_pattern_key] = {
                "interactions": 0,
                "common_topics": defaultdict(int),
                "mood_distribution": defaultdict(int)
            }
        
        self.patterns[time_pattern_key]["interactions"] += 1
        
        # Extract topic patterns
        keywords = user_input.split()[:5]  # First 5 words
        for keyword in keywords:
            if len(keyword) > 3:  # Ignore short words
                self.patterns[time_pattern_key]["common_topics"][keyword] += 1
        
        # Extract mood patterns
        if mood:
            mood_state = mood.get("mood", "neutral")
            self.patterns[time_pattern_key]["mood_distribution"][mood_state] += 1
    
    def _update_preferences(self, interaction: Dict[str, Any], outcome: Optional[Dict[str, Any]]):
        """Update user preferences based on interactions"""
        if not outcome:
            return
        
        satisfaction = outcome.get("satisfaction", 0.5)
        if satisfaction > 0.7:
            # Positive outcome - learn what worked
            context = interaction.get("context", {})
            tone_config = context.get("tone_config", {})
            
            if tone_config:
                tone_style = tone_config.get("primary", "friendly")
                if tone_style not in self.user_preferences:
                    self.user_preferences[tone_style] = {
                        "count": 0,
                        "average_satisfaction": 0.0
                    }
                
                pref = self.user_preferences[tone_style]
                pref["count"] += 1
                pref["average_satisfaction"] = (
                    (pref["average_satisfaction"] * (pref["count"] - 1) + satisfaction) / pref["count"]
                )
    
    def get_preferred_tone(self, context: Dict[str, Any]) -> Optional[str]:
        """Get preferred tone based on learned preferences"""
        if not self.user_preferences:
            return None
        
        # Find tone with highest average satisfaction
        best_tone = max(
            self.user_preferences.items(),
            key=lambda x: x[1].get("average_satisfaction", 0.0)
        )
        
        if best_tone[1].get("average_satisfaction", 0.0) > 0.7:
            return best_tone[0]
        
        return None
    
    def generate_adaptation_rule(
        self,
        condition: Dict[str, Any],
        action: Dict[str, Any],
        priority: int = 1
    ):
        """Generate a new adaptation rule"""
        rule = {
            "id": f"rule_{len(self.adaptation_rules)}_{get_timestamp()}",
            "condition": condition,
            "action": action,
            "priority": priority,
            "created_at": get_timestamp(),
            "usage_count": 0,
            "success_rate": 0.0
        }
        
        self.adaptation_rules.append(rule)
        self._save_learning_data()
        logger.info(f"Generated adaptation rule: {rule['id']}")
        return rule
    
    def get_adaptation_rules(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get applicable adaptation rules for context"""
        applicable = []
        
        for rule in self.adaptation_rules:
            condition = rule.get("condition", {})
            matches = True
            
            # Check if condition matches context
            for key, value in condition.items():
                if key not in context or context[key] != value:
                    matches = False
                    break
            
            if matches:
                applicable.append(rule)
        
        # Sort by priority
        applicable.sort(key=lambda x: x.get("priority", 0), reverse=True)
        return applicable
    
    def update_rule_performance(self, rule_id: str, success: bool):
        """Update rule performance metrics"""
        for rule in self.adaptation_rules:
            if rule.get("id") == rule_id:
                rule["usage_count"] = rule.get("usage_count", 0) + 1
                
                # Update success rate
                current_rate = rule.get("success_rate", 0.0)
                usage = rule["usage_count"]
                if success:
                    rule["success_rate"] = (current_rate * (usage - 1) + 1.0) / usage
                else:
                    rule["success_rate"] = (current_rate * (usage - 1)) / usage
                
                self._save_learning_data()
                break
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """Get insights from learned patterns"""
        insights = {
            "peak_interaction_hours": [],
            "common_topics": [],
            "preferred_tones": [],
            "adaptation_rules_count": len(self.adaptation_rules)
        }
        
        # Find peak hours
        hour_interactions = {
            hour: data.get("interactions", 0)
            for hour, data in self.patterns.items()
            if hour.startswith("hour_")
        }
        
        if hour_interactions:
            max_interactions = max(hour_interactions.values())
            insights["peak_interaction_hours"] = [
                hour.replace("hour_", "") for hour, count in hour_interactions.items()
                if count >= max_interactions * 0.8
            ]
        
        # Get common topics
        all_topics = defaultdict(int)
        for pattern_data in self.patterns.values():
            if "common_topics" in pattern_data:
                for topic, count in pattern_data["common_topics"].items():
                    all_topics[topic] += count
        
        insights["common_topics"] = [
            topic for topic, count in sorted(all_topics.items(), key=lambda x: x[1], reverse=True)[:10]
        ]
        
        # Get preferred tones
        insights["preferred_tones"] = [
            {"tone": tone, "satisfaction": data.get("average_satisfaction", 0.0)}
            for tone, data in sorted(
                self.user_preferences.items(),
                key=lambda x: x[1].get("average_satisfaction", 0.0),
                reverse=True
            )[:5]
        ]
        
        return insights

