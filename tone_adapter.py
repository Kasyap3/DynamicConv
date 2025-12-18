"""
Tone Adapter module - Adapts conversational tone based on mood and context
"""
import logging
from typing import Dict, Any, Optional
from enum import Enum

from config import SDKConfig
from mood_analyzer import MoodState

logger = logging.getLogger(__name__)

class ToneStyle(Enum):
    """Conversational tone styles"""
    EMPATHETIC = "empathetic"
    SUPPORTIVE = "supportive"
    ENCOURAGING = "encouraging"
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    FRIENDLY = "friendly"
    CALM = "calm"
    ENTHUSIASTIC = "enthusiastic"
    GENTLE = "gentle"
    MOTIVATIONAL = "motivational"

class ToneAdapter:
    """Adapts conversational tone based on user mood and context"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.tone_mappings = self._initialize_tone_mappings()
    
    def _initialize_tone_mappings(self) -> Dict[str, Dict[str, Any]]:
        """Initialize mood to tone mappings"""
        return {
            MoodState.VERY_SAD.value: {
                "primary": ToneStyle.EMPATHETIC.value,
                "secondary": ToneStyle.SUPPORTIVE.value,
                "characteristics": {
                    "warmth": 0.9,
                    "pace": 0.6,
                    "formality": 0.4,
                    "enthusiasm": 0.3
                },
                "phrases": [
                    "I understand this is difficult",
                    "I'm here to support you",
                    "Take your time"
                ]
            },
            MoodState.SAD.value: {
                "primary": ToneStyle.SUPPORTIVE.value,
                "secondary": ToneStyle.EMPATHETIC.value,
                "characteristics": {
                    "warmth": 0.8,
                    "pace": 0.7,
                    "formality": 0.4,
                    "enthusiasm": 0.4
                },
                "phrases": [
                    "I'm here for you",
                    "How can I help?",
                    "Let's work through this together"
                ]
            },
            MoodState.STRESSED.value: {
                "primary": ToneStyle.CALM.value,
                "secondary": ToneStyle.SUPPORTIVE.value,
                "characteristics": {
                    "warmth": 0.7,
                    "pace": 0.5,
                    "formality": 0.5,
                    "enthusiasm": 0.3
                },
                "phrases": [
                    "Let's take a deep breath",
                    "I can help you organize this",
                    "One step at a time"
                ]
            },
            MoodState.ANXIOUS.value: {
                "primary": ToneStyle.CALM.value,
                "secondary": ToneStyle.GENTLE.value,
                "characteristics": {
                    "warmth": 0.8,
                    "pace": 0.6,
                    "formality": 0.4,
                    "enthusiasm": 0.3
                },
                "phrases": [
                    "Everything will be okay",
                    "Let's focus on what we can control",
                    "I'm here to help"
                ]
            },
            MoodState.TIRED.value: {
                "primary": ToneStyle.GENTLE.value,
                "secondary": ToneStyle.SUPPORTIVE.value,
                "characteristics": {
                    "warmth": 0.7,
                    "pace": 0.5,
                    "formality": 0.4,
                    "enthusiasm": 0.2
                },
                "phrases": [
                    "I understand you're tired",
                    "Let's keep things simple",
                    "Rest is important"
                ]
            },
            MoodState.NEUTRAL.value: {
                "primary": ToneStyle.FRIENDLY.value,
                "secondary": ToneStyle.PROFESSIONAL.value,
                "characteristics": {
                    "warmth": 0.6,
                    "pace": 0.7,
                    "formality": 0.5,
                    "enthusiasm": 0.5
                },
                "phrases": [
                    "How can I help?",
                    "Let me assist you with that",
                    "I'm here to help"
                ]
            },
            MoodState.HAPPY.value: {
                "primary": ToneStyle.FRIENDLY.value,
                "secondary": ToneStyle.ENCOURAGING.value,
                "characteristics": {
                    "warmth": 0.7,
                    "pace": 0.8,
                    "formality": 0.3,
                    "enthusiasm": 0.7
                },
                "phrases": [
                    "Great to hear!",
                    "That's wonderful",
                    "I'm glad to help"
                ]
            },
            MoodState.EXCITED.value: {
                "primary": ToneStyle.ENTHUSIASTIC.value,
                "secondary": ToneStyle.MOTIVATIONAL.value,
                "characteristics": {
                    "warmth": 0.8,
                    "pace": 0.9,
                    "formality": 0.2,
                    "enthusiasm": 0.9
                },
                "phrases": [
                    "That's amazing!",
                    "I'm excited for you!",
                    "Let's make this happen!"
                ]
            },
            MoodState.ENERGETIC.value: {
                "primary": ToneStyle.MOTIVATIONAL.value,
                "secondary": ToneStyle.ENTHUSIASTIC.value,
                "characteristics": {
                    "warmth": 0.7,
                    "pace": 0.9,
                    "formality": 0.3,
                    "enthusiasm": 0.8
                },
                "phrases": [
                    "You've got this!",
                    "Let's tackle this together",
                    "I'm ready when you are"
                ]
            }
        }
    
    def get_tone_for_mood(self, mood: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get appropriate tone configuration for mood"""
        logger.info(f"Adapting tone for mood: {mood}")
        
        # Get base tone mapping
        tone_config = self.tone_mappings.get(mood, self.tone_mappings[MoodState.NEUTRAL.value])
        
        # Adjust based on context if provided
        if context:
            tone_config = self._adjust_tone_for_context(tone_config, context)
        
        return tone_config
    
    def _adjust_tone_for_context(
        self, 
        tone_config: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Adjust tone based on additional context"""
        adjusted = tone_config.copy()
        characteristics = adjusted["characteristics"].copy()
        
        # Adjust based on time of day
        from datetime import datetime
        hour = datetime.now().hour
        if hour < 6 or hour > 22:
            characteristics["pace"] *= 0.8  # Slower at night
            characteristics["enthusiasm"] *= 0.7
        
        # Adjust based on health status
        health = context.get("current_health", {})
        if health.get("stress_level", 0) > 0.7:
            characteristics["pace"] *= 0.7
            characteristics["warmth"] = min(1.0, characteristics["warmth"] * 1.1)
        
        # Adjust based on recent interactions
        recent_history = context.get("recent_history", [])
        if len(recent_history) > 5:
            # User has been very active, keep it brief
            characteristics["pace"] = min(1.0, characteristics["pace"] * 1.1)
        
        adjusted["characteristics"] = characteristics
        return adjusted
    
    def generate_tone_prompt(self, tone_config: Dict[str, Any]) -> str:
        """Generate a prompt for LLM to follow the tone"""
        primary = tone_config["primary"]
        secondary = tone_config["secondary"]
        chars = tone_config["characteristics"]
        
        prompt = f"""You are a conversational AI assistant. Your tone should be:
- Primary style: {primary}
- Secondary style: {secondary}
- Characteristics:
  * Warmth level: {chars['warmth']:.1f}/1.0
  * Speaking pace: {chars['pace']:.1f}/1.0
  * Formality: {chars['formality']:.1f}/1.0
  * Enthusiasm: {chars['enthusiasm']:.1f}/1.0

Use phrases like: {', '.join(tone_config.get('phrases', []))}

Adapt your responses to match this tone while being helpful and accurate."""
        
        return prompt
    
    def adapt_response(self, response: str, tone_config: Dict[str, Any]) -> str:
        """Adapt a response to match the tone (post-processing)"""
        # This is a simple post-processing step
        # In a full implementation, the LLM would generate responses in the right tone
        
        characteristics = tone_config["characteristics"]
        
        # Adjust punctuation based on enthusiasm
        if characteristics["enthusiasm"] > 0.7:
            if response.endswith('.'):
                response = response[:-1] + '!'
        
        # Add empathetic phrases if needed
        if tone_config["primary"] == ToneStyle.EMPATHETIC.value:
            if not any(phrase.lower() in response.lower() for phrase in tone_config.get("phrases", [])):
                # Could prepend empathetic phrase, but better to let LLM handle it
                pass
        
        return response

