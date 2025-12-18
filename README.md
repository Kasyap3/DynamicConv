# Dynamic Conversation SDK

**Context-Aware Empathy with Adaptive Conversational Tone**

An intelligent SDK that enables empathetic conversations by dynamically adapting tone based on user mood, health, activity, and personal context. Built with LangChain and LangGraph for multi-platform deployment across wearables, mobile devices, and desktop applications.

## Overview

The Dynamic Conversation SDK provides a comprehensive framework for building context-aware conversational agents that understand and adapt to user emotional states, health metrics, and behavioral patterns. The system continuously learns from interactions to improve response quality and tone appropriateness.

## Key Features

**Context-Aware Intelligence**
- Real-time mood detection from health data, activity patterns, and conversation analysis
- Dynamic tone adaptation across multiple styles (empathetic, supportive, enthusiastic, professional)
- Multi-source data integration (health, calendar, knowledge base, interaction history)

**Self-Improving Architecture**
- Continuous learning from user feedback and interaction outcomes
- Performance metric tracking and automatic improvement identification
- Pattern recognition for time-based, topic-based, and mood-based interactions

**Knowledge Management**
- Structured knowledge graph with entity-relationship modeling
- Long-term memory storage (episodic, semantic, procedural)
- Context-aware knowledge retrieval and relevance scoring

**Reactive Capabilities**
- Event-driven architecture responding to health alerts, mood changes, calendar reminders
- Proactive support triggers based on detected patterns
- Scheduled reactions and time-based interventions

**Platform Adaptation**
- Automatic optimization for wearables, mobile, desktop, and web platforms
- Device capability detection and feature adaptation
- Battery-optimized configurations for resource-constrained devices

## Interactive Demo

Experience the SDK capabilities through our interactive web demo. The demo provides a comprehensive visualization of all core features in action.

![Demo Interface - Main Dashboard](Screenshot%202025-12-18%20at%2013.54.34.png)

![Demo Interface - Knowledge Graph & Analytics](Screenshot%202025-12-18%20at%2013.54.54.png)

**View the Demo:**
```bash
# Open demo.html in your browser
open demo.html
# Or simply double-click demo.html
```

## Architecture

### Core Components

**Conversation Agent** (`conversation_agent.py`)
- LangGraph-based conversation flow orchestration
- Context collection, mood analysis, tone adaptation, response generation
- Integration with LangChain for LLM interactions

**Mood Analyzer** (`mood_analyzer.py`)
- Multi-factor mood detection (stress, sleep, activity, sentiment)
- Mood state classification and trend analysis
- Confidence scoring and historical tracking

**Tone Adapter** (`tone_adapter.py`)
- Dynamic tone style selection based on mood and context
- Characteristic tuning (warmth, pace, formality, enthusiasm)
- Context-aware tone adjustments

**Self-Improving Agent** (`self_improving_agent.py`)
- Feedback collection and analysis
- Performance metric tracking
- Improvement suggestion generation and application

**Learning Engine** (`learning_engine.py`)
- Pattern extraction from interactions
- User preference learning
- Adaptation rule generation and management

**Knowledge Graph** (`knowledge_graph.py`)
- Entity-relationship modeling
- Graph traversal and path finding
- Structured knowledge queries

**Reactive Agent** (`reactive_agent.py`)
- Event handler registration and execution
- Scheduled reaction management
- Event history and statistics


## Installation

```bash
pip install -r requirements.txt
```

Or install as a package:

```bash
pip install -e .
```

### Optional Extensions

- Voice features: `pip install -e ".[voice]"`
- Health integrations: `pip install -e ".[health]"`
- Calendar integrations: `pip install -e ".[calendar]"`

## Configuration

Set environment variables:

```bash
export OPENAI_API_KEY="your-api-key"
export ANTHROPIC_API_KEY="your-api-key"  # Optional
```

Platform configuration:

```python
from config import SDKConfig
from sdk import DynamicConversationSDK

config = SDKConfig()
config.platform = "mobile"  # auto, mobile, wearable, desktop
config.enable_voice = True
config.enable_calendar = True

sdk = DynamicConversationSDK(config)
sdk.initialize()
```


## Integrations

**Health Platforms**
Apple Health, Google Fit, Fitbit, Garmin, Samsung Health, Strava, MyFitnessPal

**Calendar Providers**
Google Calendar, Apple Calendar, Microsoft Outlook/Exchange

## Project Structure

```
Dynamic Conv/
├── Core Components (14 files)
│   ├── conversation_agent.py    # LangGraph conversation orchestration
│   ├── mood_analyzer.py         # Mood detection and analysis
│   ├── tone_adapter.py          # Dynamic tone adaptation
│   ├── self_improving_agent.py  # Learning and improvement
│   ├── learning_engine.py        # Pattern extraction and adaptation
│   ├── knowledge_graph.py       # Graph-based knowledge management
│   ├── reactive_agent.py        # Event-driven reactions
│   └── [7 additional core files]
├── health/                      # Health tracking and analysis
├── knowledge/                   # Knowledge and memory systems
├── platform/                    # Platform adaptations
├── demo.html                    # Interactive web demo
└── requirements.txt
```

## Development

Run the demo application:

```bash
python main.py [platform]
```

Platform options: `mobile`, `wearable`, `desktop`, or omit for auto-detection.



## API Overview

**SDK Core**
- `initialize()` - Initialize SDK components
- `chat(message, use_voice)` - Send message and receive response
- `schedule_event(...)` - Create calendar events
- `get_upcoming_events(hours)` - Retrieve scheduled events
- `sync_data()` - Synchronize all data sources
- `get_user_context()` - Get current user context

**Self-Improving Agent**
- `record_feedback(...)` - Record user feedback
- `get_improvement_suggestions()` - Get improvement recommendations
- `apply_improvement(...)` - Apply identified improvements

**Learning Engine**
- `learn_from_interaction(...)` - Process interaction for learning
- `get_learning_insights()` - Retrieve learning statistics
- `get_adaptation_rules(context)` - Get applicable adaptation rules

**Knowledge Graph**
- `add_entity(...)` - Add entity to graph
- `add_relationship(...)` - Create entity relationships
- `get_related_entities(...)` - Traverse graph relationships
- `query_graph(query)` - Search knowledge graph

**Reactive Agent**
- `register_handler(event_type, handler)` - Register event handlers
- `trigger_event(event_type, data)` - Trigger event processing
- `schedule_reaction(...)` - Schedule future reactions
