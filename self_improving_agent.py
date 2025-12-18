"""
Self-Improving Agent module - Agent that learns and improves from interactions
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path

from config import SDKConfig
from utils import save_json, load_json, get_timestamp

logger = logging.getLogger(__name__)

class SelfImprovingAgent:
    """Agent that learns and improves from user interactions"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.learning_file = config.data_dir / "learning_data.json"
        self.improvements: List[Dict[str, Any]] = []
        self.feedback_history: List[Dict[str, Any]] = []
        self.performance_metrics: Dict[str, Any] = {}
        self._load_learning_data()
    
    def _load_learning_data(self):
        """Load learning data from storage"""
        data = load_json(self.learning_file)
        if data:
            self.improvements = data.get("improvements", [])
            self.feedback_history = data.get("feedback_history", [])
            self.performance_metrics = data.get("performance_metrics", {})
    
    def _save_learning_data(self):
        """Save learning data to storage"""
        data = {
            "improvements": self.improvements,
            "feedback_history": self.feedback_history,
            "performance_metrics": self.performance_metrics,
            "last_updated": get_timestamp()
        }
        save_json(self.learning_file, data)
    
    def record_feedback(
        self,
        interaction_id: str,
        feedback_type: str,
        feedback_value: float,
        feedback_text: Optional[str] = None
    ):
        """Record user feedback for learning"""
        logger.info(f"Recording feedback: {feedback_type} = {feedback_value}")
        
        feedback = {
            "interaction_id": interaction_id,
            "feedback_type": feedback_type,  # "satisfaction", "helpfulness", "tone_match", etc.
            "feedback_value": feedback_value,  # 0.0 to 1.0
            "feedback_text": feedback_text,
            "timestamp": get_timestamp()
        }
        
        self.feedback_history.append(feedback)
        # Keep only recent feedback
        self.feedback_history = self.feedback_history[-1000:]
        
        # Analyze feedback for improvements
        self._analyze_feedback(feedback)
        self._save_learning_data()
    
    def _analyze_feedback(self, feedback: Dict[str, Any]):
        """Analyze feedback to identify improvement opportunities"""
        feedback_value = feedback.get("feedback_value", 0.5)
        
        if feedback_value < 0.4:
            # Negative feedback - identify improvement
            improvement = {
                "type": "tone_adjustment" if feedback.get("feedback_type") == "tone_match" else "response_quality",
                "issue": feedback.get("feedback_text", "Low satisfaction"),
                "feedback_value": feedback_value,
                "timestamp": get_timestamp(),
                "status": "pending"
            }
            self.improvements.append(improvement)
            logger.info(f"Identified improvement opportunity: {improvement['type']}")
    
    def update_performance_metric(self, metric_name: str, value: float):
        """Update performance metrics"""
        if metric_name not in self.performance_metrics:
            self.performance_metrics[metric_name] = {
                "values": [],
                "average": 0.0,
                "trend": "stable"
            }
        
        self.performance_metrics[metric_name]["values"].append({
            "value": value,
            "timestamp": get_timestamp()
        })
        
        # Keep only recent values
        values = self.performance_metrics[metric_name]["values"]
        if len(values) > 100:
            self.performance_metrics[metric_name]["values"] = values[-100:]
        
        # Update average
        all_values = [v["value"] for v in self.performance_metrics[metric_name]["values"]]
        self.performance_metrics[metric_name]["average"] = sum(all_values) / len(all_values)
        
        # Calculate trend
        if len(all_values) >= 2:
            recent_avg = sum(all_values[-10:]) / min(10, len(all_values))
            previous_avg = sum(all_values[-20:-10]) / min(10, len(all_values) - 10) if len(all_values) >= 20 else recent_avg
            if recent_avg > previous_avg * 1.1:
                self.performance_metrics[metric_name]["trend"] = "improving"
            elif recent_avg < previous_avg * 0.9:
                self.performance_metrics[metric_name]["trend"] = "declining"
            else:
                self.performance_metrics[metric_name]["trend"] = "stable"
        
        self._save_learning_data()
    
    def get_improvement_suggestions(self) -> List[Dict[str, Any]]:
        """Get suggestions for improvements"""
        pending_improvements = [
            imp for imp in self.improvements
            if imp.get("status") == "pending"
        ]
        
        # Group by type
        suggestions = {}
        for imp in pending_improvements:
            imp_type = imp.get("type", "general")
            if imp_type not in suggestions:
                suggestions[imp_type] = []
            suggestions[imp_type].append(imp)
        
        return [
            {
                "type": imp_type,
                "count": len(imps),
                "priority": "high" if len(imps) > 3 else "medium"
            }
            for imp_type, imps in suggestions.items()
        ]
    
    def apply_improvement(self, improvement_id: str, changes: Dict[str, Any]) -> bool:
        """Apply an improvement"""
        for i, imp in enumerate(self.improvements):
            if imp.get("id") == improvement_id or i == len(self.improvements) - 1:
                self.improvements[i].update(changes)
                self.improvements[i]["status"] = "applied"
                self.improvements[i]["applied_at"] = get_timestamp()
                self._save_learning_data()
                logger.info(f"Applied improvement: {improvement_id}")
                return True
        return False
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Get summary of learning progress"""
        return {
            "total_feedback": len(self.feedback_history),
            "pending_improvements": len([i for i in self.improvements if i.get("status") == "pending"]),
            "applied_improvements": len([i for i in self.improvements if i.get("status") == "applied"]),
            "performance_metrics": {
                name: {
                    "average": metric["average"],
                    "trend": metric["trend"]
                }
                for name, metric in self.performance_metrics.items()
            }
        }

