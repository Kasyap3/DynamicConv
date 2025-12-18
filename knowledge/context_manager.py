"""
Context Manager module - Manages conversation context
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

from config import SDKConfig
from utils import filter_recent_items

logger = logging.getLogger(__name__)

class ContextManager:
    """Manages conversation context and history"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.context_window_size = config.context_window_size
        self.conversation_context: List[Dict[str, Any]] = []
    
    def add_to_context(self, interaction: Dict[str, Any]):
        """Add an interaction to context"""
        logger.debug("Adding interaction to context...")
        
        interaction["timestamp"] = datetime.now().isoformat()
        self.conversation_context.append(interaction)
        
        # Keep only recent context
        if len(self.conversation_context) > self.context_window_size * 2:
            self.conversation_context = self.conversation_context[-self.context_window_size:]
    
    def get_context(self, include_metadata: bool = True) -> List[Dict[str, Any]]:
        """Get current conversation context"""
        context = self.conversation_context[-self.context_window_size:]
        
        if not include_metadata:
            # Return only essential information
            return [
                {
                    "role": item.get("role", "user"),
                    "content": item.get("content", item.get("text", ""))
                }
                for item in context
            ]
        
        return context
    
    def build_context_summary(self, additional_data: Optional[Dict[str, Any]] = None) -> str:
        """Build a text summary of the context"""
        context_items = self.get_context(include_metadata=False)
        
        summary_parts = []
        
        # Add conversation history
        if context_items:
            summary_parts.append("Recent conversation:")
            for item in context_items[-5:]:  # Last 5 interactions
                role = item.get("role", "user")
                content = item.get("content", "")[:100]  # Truncate
                summary_parts.append(f"  {role}: {content}")
        
        # Add additional context
        if additional_data:
            if "mood" in additional_data:
                mood = additional_data["mood"]
                summary_parts.append(f"\nUser mood: {mood.get('mood', 'unknown')}")
            
            if "health" in additional_data:
                health = additional_data["health"]
                summary_parts.append(f"Health status: Stress {health.get('stress_level', 0):.1f}")
            
            if "upcoming_events" in additional_data:
                events = additional_data["upcoming_events"]
                if events:
                    summary_parts.append(f"\nUpcoming events: {len(events)}")
        
        return "\n".join(summary_parts)
    
    def clear_context(self):
        """Clear conversation context"""
        logger.info("Clearing conversation context...")
        self.conversation_context = []
    
    def get_context_for_llm(self, max_tokens: int = 1000) -> str:
        """Get formatted context for LLM input"""
        context_items = self.get_context(include_metadata=False)
        
        # Format as conversation history
        formatted = []
        for item in context_items:
            role = item.get("role", "user")
            content = item.get("content", "")
            formatted.append(f"{role.capitalize()}: {content}")
        
        return "\n".join(formatted)
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities from text (simplified)"""
        # Placeholder for NER - in production would use spaCy or similar
        entities = {
            "people": [],
            "locations": [],
            "dates": [],
            "topics": []
        }
        
        # Simple keyword-based extraction
        # In production, would use proper NER models
        text_lower = text.lower()
        
        # Date keywords
        date_keywords = ["today", "tomorrow", "monday", "tuesday", "wednesday", 
                        "thursday", "friday", "saturday", "sunday", "next week"]
        for keyword in date_keywords:
            if keyword in text_lower:
                entities["dates"].append(keyword)
        
        return entities
    
    def update_context_with_entities(self, entities: Dict[str, List[str]]):
        """Update context with extracted entities"""
        # Store entities for future reference
        if entities:
            entity_entry = {
                "type": "entities",
                "entities": entities,
                "timestamp": datetime.now().isoformat()
            }
            self.conversation_context.append(entity_entry)

