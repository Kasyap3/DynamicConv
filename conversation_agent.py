"""
Conversation Agent module - Main conversation agent using LangChain and LangGraph
"""
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime

try:
    from langchain.chat_models import ChatOpenAI
    from langchain.schema import HumanMessage, AIMessage, SystemMessage
    from langchain.memory import ConversationBufferMemory
except ImportError:
    # Fallback for newer LangChain versions
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    from langchain.memory import ConversationBufferMemory

try:
    from langgraph.graph import StateGraph, END
    from langgraph.graph.message import add_messages
except ImportError:
    # Fallback if langgraph is not available
    StateGraph = None
    END = None
    add_messages = None

from config import SDKConfig
from data_collector import DataCollector
from mood_analyzer import MoodAnalyzer
from tone_adapter import ToneAdapter
from calendar_manager import CalendarManager
from voice_handler import VoiceHandler
from knowledge.knowledge_base import KnowledgeBase
from knowledge.context_manager import ContextManager

logger = logging.getLogger(__name__)

class ConversationState:
    """State for the conversation graph"""
    messages: List[Any]
    mood: Optional[Dict[str, Any]]
    context: Optional[Dict[str, Any]]
    tone_config: Optional[Dict[str, Any]]

class ConversationAgent:
    """Main conversation agent using LangChain and LangGraph"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.data_collector = DataCollector(config)
        self.mood_analyzer = MoodAnalyzer(config)
        self.tone_adapter = ToneAdapter(config)
        self.calendar_manager = CalendarManager(config)
        self.voice_handler = VoiceHandler(config)
        self.knowledge_base = KnowledgeBase(config)
        self.context_manager = ContextManager(config)
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            temperature=config.temperature,
            model_name="gpt-4" if config.openai_api_key else "gpt-3.5-turbo"
        )
        
        # Initialize memory
        self.memory = ConversationBufferMemory(
            return_messages=True,
            max_token_limit=2000
        )
        
        # Build conversation graph
        self.graph = self._build_conversation_graph()
    
    def _build_conversation_graph(self) -> StateGraph:
        """Build LangGraph conversation flow"""
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("collect_context", self._collect_context_node)
        workflow.add_node("analyze_mood", self._analyze_mood_node)
        workflow.add_node("adapt_tone", self._adapt_tone_node)
        workflow.add_node("generate_response", self._generate_response_node)
        workflow.add_node("process_action", self._process_action_node)
        
        # Set entry point
        workflow.set_entry_point("collect_context")
        
        # Add edges
        workflow.add_edge("collect_context", "analyze_mood")
        workflow.add_edge("analyze_mood", "adapt_tone")
        workflow.add_edge("adapt_tone", "generate_response")
        workflow.add_edge("generate_response", "process_action")
        workflow.add_edge("process_action", END)
        
        return workflow.compile()
    
    def _collect_context_node(self, state: ConversationState) -> ConversationState:
        """Collect context for conversation"""
        logger.info("Collecting context...")
        context = self.data_collector.get_recent_context(hours=24)
        state.context = context
        return state
    
    def _analyze_mood_node(self, state: ConversationState) -> ConversationState:
        """Analyze user mood"""
        logger.info("Analyzing mood...")
        mood = self.mood_analyzer.analyze_mood(state.context)
        state.mood = mood
        return state
    
    def _adapt_tone_node(self, state: ConversationState) -> ConversationState:
        """Adapt tone based on mood"""
        logger.info("Adapting tone...")
        mood_state = state.mood.get("mood") if state.mood else "neutral"
        tone_config = self.tone_adapter.get_tone_for_mood(mood_state, state.context)
        state.tone_config = tone_config
        return state
    
    def _generate_response_node(self, state: ConversationState) -> ConversationState:
        """Generate response using LLM"""
        logger.info("Generating response...")
        
        # Build messages
        messages = []
        
        # System message with tone and context
        system_prompt = self._build_system_prompt(state)
        messages.append(SystemMessage(content=system_prompt))
        
        # Add conversation history
        if hasattr(self.memory, 'chat_memory'):
            messages.extend(self.memory.chat_memory.messages[-self.config.context_window_size:])
        
        # Add current user message
        if state.messages:
            messages.append(HumanMessage(content=state.messages[-1].content))
        
        # Generate response
        response = self.llm(messages)
        
        # Add response to state
        state.messages.append(response)
        
        return state
    
    def _process_action_node(self, state: ConversationState) -> ConversationState:
        """Process any actions requested in the conversation"""
        logger.info("Processing actions...")
        
        # Extract actions from response
        response_text = state.messages[-1].content if state.messages else ""
        
        # Check for calendar actions
        if "schedule" in response_text.lower() or "calendar" in response_text.lower():
            self._handle_calendar_action(response_text)
        
        # Store interaction in history
        self.data_collector.collect_history({
            "user_input": state.messages[-2].content if len(state.messages) >= 2 else "",
            "assistant_response": response_text,
            "mood": state.mood,
            "tone": state.tone_config
        })
        
        return state
    
    def _build_system_prompt(self, state: ConversationState) -> str:
        """Build system prompt with context and tone"""
        tone_prompt = ""
        if state.tone_config:
            tone_prompt = self.tone_adapter.generate_tone_prompt(state.tone_config)
        
        context_info = ""
        if state.context:
            recent_activity = state.context.get("recent_activity", [])
            current_health = state.context.get("current_health", {})
            
            context_info = f"""
User Context:
- Recent activities: {len(recent_activity)} activities in last 24 hours
- Health status: Stress level {current_health.get('stress_level', 0):.1f}, Sleep quality {current_health.get('sleep_quality', 0):.1f}
- Current mood: {state.mood.get('mood', 'unknown') if state.mood else 'unknown'}
"""
        
        knowledge_info = self.knowledge_base.get_relevant_knowledge(state.messages[-1].content if state.messages else "")
        
        prompt = f"""You are a helpful, empathetic AI assistant that adapts to the user's mood and context.

{tone_prompt}

{context_info}

User Knowledge:
{knowledge_info}

You can help with:
- Scheduling calendar events
- Providing emotional support
- Answering questions
- Managing tasks
- Health and wellness advice

Be natural, empathetic, and adapt your communication style to the user's current state."""
        
        return prompt
    
    def _handle_calendar_action(self, response_text: str):
        """Handle calendar-related actions"""
        # Simple extraction - in production would use NER or structured extraction
        logger.info("Handling calendar action...")
        # Placeholder for calendar action handling
    
    def chat(self, user_input: str, use_voice: bool = False) -> str:
        """Main chat interface"""
        logger.info(f"Processing user input: {user_input[:50]}...")
        
        # Convert voice input if needed
        if use_voice and self.config.enable_voice:
            # Would process audio input here
            pass
        
        # Create initial state
        initial_state = ConversationState()
        initial_state.messages = [HumanMessage(content=user_input)]
        initial_state.mood = None
        initial_state.context = None
        initial_state.tone_config = None
        
        # Run conversation graph
        final_state = self.graph.invoke(initial_state)
        
        # Get response
        response = final_state.messages[-1].content if final_state.messages else "I'm sorry, I couldn't generate a response."
        
        # Update memory
        self.memory.chat_memory.add_user_message(user_input)
        self.memory.chat_memory.add_ai_message(response)
        
        # Convert to voice if needed
        if use_voice and self.config.enable_voice:
            self.voice_handler.text_to_speech(response, final_state.tone_config)
        
        return response
    
    def schedule_event(
        self,
        title: str,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Schedule a calendar event"""
        return self.calendar_manager.create_event(
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description
        )
    
    def get_upcoming_events(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get upcoming calendar events"""
        return self.calendar_manager.get_upcoming_events(hours=hours)

