"""
Knowledge Base module - Stores and retrieves knowledge about the user
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from config import SDKConfig
from utils import save_json, load_json, get_timestamp, hash_string

logger = logging.getLogger(__name__)

class KnowledgeBase:
    """Stores and manages knowledge about the user"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.knowledge_file = config.data_dir / "knowledge_base.json"
        self.knowledge: Dict[str, Any] = {}
        self._load_knowledge()
    
    def _load_knowledge(self):
        """Load knowledge base from storage"""
        data = load_json(self.knowledge_file)
        if data:
            self.knowledge = data
        else:
            self.knowledge = {
                "personal_info": {},
                "preferences": {},
                "relationships": {},
                "interests": [],
                "goals": [],
                "facts": [],
                "last_updated": None
            }
    
    def _save_knowledge(self):
        """Save knowledge base to storage"""
        self.knowledge["last_updated"] = get_timestamp()
        save_json(self.knowledge_file, self.knowledge)
    
    def add_knowledge(self, knowledge_data: Dict[str, Any]):
        """Add knowledge about the user"""
        logger.info("Adding knowledge to knowledge base...")
        
        # Merge new knowledge with existing
        if "personal_info" in knowledge_data:
            self.knowledge["personal_info"].update(knowledge_data["personal_info"])
        
        if "preferences" in knowledge_data:
            self.knowledge["preferences"].update(knowledge_data["preferences"])
        
        if "relationships" in knowledge_data:
            self.knowledge["relationships"].update(knowledge_data["relationships"])
        
        if "interests" in knowledge_data:
            existing_interests = set(self.knowledge.get("interests", []))
            new_interests = set(knowledge_data["interests"])
            self.knowledge["interests"] = list(existing_interests | new_interests)
        
        if "goals" in knowledge_data:
            for goal in knowledge_data["goals"]:
                if goal not in self.knowledge.get("goals", []):
                    self.knowledge.setdefault("goals", []).append(goal)
        
        if "facts" in knowledge_data:
            for fact in knowledge_data["facts"]:
                fact_id = hash_string(str(fact))
                if not any(f.get("id") == fact_id for f in self.knowledge.get("facts", [])):
                    self.knowledge.setdefault("facts", []).append({
                        "id": fact_id,
                        "content": fact,
                        "timestamp": get_timestamp()
                    })
        
        self._save_knowledge()
    
    def get_personal_info(self) -> Dict[str, Any]:
        """Get personal information"""
        return self.knowledge.get("personal_info", {}).copy()
    
    def get_preferences(self) -> Dict[str, Any]:
        """Get user preferences"""
        return self.knowledge.get("preferences", {}).copy()
    
    def get_interests(self) -> List[str]:
        """Get user interests"""
        return self.knowledge.get("interests", []).copy()
    
    def get_goals(self) -> List[str]:
        """Get user goals"""
        return self.knowledge.get("goals", []).copy()
    
    def get_relevant_knowledge(self, query: str) -> str:
        """Get relevant knowledge for a query"""
        query_lower = query.lower()
        relevant_info = []
        
        # Check personal info
        personal_info = self.get_personal_info()
        for key, value in personal_info.items():
            if key.lower() in query_lower or str(value).lower() in query_lower:
                relevant_info.append(f"{key}: {value}")
        
        # Check interests
        interests = self.get_interests()
        for interest in interests:
            if interest.lower() in query_lower:
                relevant_info.append(f"Interested in: {interest}")
        
        # Check goals
        goals = self.get_goals()
        for goal in goals:
            if any(word in query_lower for word in goal.lower().split()):
                relevant_info.append(f"Goal: {goal}")
        
        # Check facts
        facts = self.knowledge.get("facts", [])
        for fact in facts[-10:]:  # Recent facts
            fact_content = fact.get("content", "")
            if any(word in query_lower for word in fact_content.lower().split()[:5]):
                relevant_info.append(fact_content)
        
        if relevant_info:
            return "\n".join(relevant_info[:5])  # Top 5 relevant items
        return "No specific relevant knowledge found."
    
    def update_preference(self, category: str, preference: Any):
        """Update a user preference"""
        logger.info(f"Updating preference: {category}")
        self.knowledge.setdefault("preferences", {})[category] = preference
        self._save_knowledge()
    
    def add_interest(self, interest: str):
        """Add an interest"""
        logger.info(f"Adding interest: {interest}")
        interests = self.knowledge.get("interests", [])
        if interest not in interests:
            interests.append(interest)
            self.knowledge["interests"] = interests
            self._save_knowledge()
    
    def add_goal(self, goal: str):
        """Add a goal"""
        logger.info(f"Adding goal: {goal}")
        goals = self.knowledge.get("goals", [])
        if goal not in goals:
            goals.append(goal)
            self.knowledge["goals"] = goals
            self._save_knowledge()
    
    def add_fact(self, fact: str):
        """Add a fact about the user"""
        logger.info(f"Adding fact: {fact}")
        fact_entry = {
            "id": hash_string(fact),
            "content": fact,
            "timestamp": get_timestamp()
        }
        self.knowledge.setdefault("facts", []).append(fact_entry)
        # Keep only recent facts
        self.knowledge["facts"] = self.knowledge["facts"][-100:]
        self._save_knowledge()
    
    def search_knowledge(self, search_term: str) -> List[Dict[str, Any]]:
        """Search knowledge base"""
        search_lower = search_term.lower()
        results = []
        
        # Search in all knowledge categories
        for key, value in self.knowledge.items():
            if key == "last_updated":
                continue
            
            if isinstance(value, dict):
                for k, v in value.items():
                    if search_lower in str(k).lower() or search_lower in str(v).lower():
                        results.append({"category": key, "key": k, "value": v})
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        item_str = str(item)
                    else:
                        item_str = str(item)
                    if search_lower in item_str.lower():
                        results.append({"category": key, "content": item})
        
        return results

