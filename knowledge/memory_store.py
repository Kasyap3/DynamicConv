"""
Memory Store module - Long-term memory storage and retrieval
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

from config import SDKConfig
from utils import save_json, load_json, get_timestamp, hash_string

logger = logging.getLogger(__name__)

class MemoryStore:
    """Manages long-term memory storage"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.memory_file = config.data_dir / "memory_store.json"
        self.memories: Dict[str, Any] = {}
        self._load_memories()
    
    def _load_memories(self):
        """Load memories from storage"""
        data = load_json(self.memory_file)
        if data:
            self.memories = data
        else:
            self.memories = {
                "episodic": [],  # Specific events
                "semantic": {},   # General knowledge
                "procedural": [], # How-to knowledge
                "last_updated": None
            }
    
    def _save_memories(self):
        """Save memories to storage"""
        self.memories["last_updated"] = get_timestamp()
        save_json(self.memory_file, self.memories)
    
    def store_episodic_memory(self, event: str, details: Optional[Dict[str, Any]] = None):
        """Store an episodic memory (specific event)"""
        logger.info(f"Storing episodic memory: {event}")
        
        memory = {
            "id": hash_string(event + get_timestamp()),
            "event": event,
            "details": details or {},
            "timestamp": get_timestamp(),
            "access_count": 0,
            "last_accessed": None
        }
        
        self.memories["episodic"].append(memory)
        # Keep only recent episodic memories
        self.memories["episodic"] = self.memories["episodic"][-500:]
        self._save_memories()
    
    def store_semantic_memory(self, concept: str, information: Any):
        """Store semantic memory (general knowledge)"""
        logger.info(f"Storing semantic memory: {concept}")
        
        self.memories["semantic"][concept] = {
            "information": information,
            "timestamp": get_timestamp(),
            "access_count": 0,
            "last_accessed": None
        }
        self._save_memories()
    
    def store_procedural_memory(self, procedure: str, steps: List[str]):
        """Store procedural memory (how-to knowledge)"""
        logger.info(f"Storing procedural memory: {procedure}")
        
        memory = {
            "id": hash_string(procedure),
            "procedure": procedure,
            "steps": steps,
            "timestamp": get_timestamp(),
            "access_count": 0,
            "last_accessed": None
        }
        
        self.memories["procedural"].append(memory)
        # Keep only recent procedural memories
        self.memories["procedural"] = self.memories["procedural"][-100:]
        self._save_memories()
    
    def retrieve_episodic_memories(
        self,
        query: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant episodic memories"""
        query_lower = query.lower()
        relevant = []
        
        for memory in self.memories["episodic"]:
            event = memory.get("event", "")
            if query_lower in event.lower():
                memory["access_count"] = memory.get("access_count", 0) + 1
                memory["last_accessed"] = get_timestamp()
                relevant.append(memory)
        
        # Sort by relevance (access count, recency)
        relevant.sort(
            key=lambda x: (
                x.get("access_count", 0),
                datetime.fromisoformat(x.get("timestamp", "2000-01-01"))
            ),
            reverse=True
        )
        
        self._save_memories()
        return relevant[:limit]
    
    def retrieve_semantic_memory(self, concept: str) -> Optional[Any]:
        """Retrieve semantic memory"""
        if concept in self.memories["semantic"]:
            memory = self.memories["semantic"][concept]
            memory["access_count"] = memory.get("access_count", 0) + 1
            memory["last_accessed"] = get_timestamp()
            self._save_memories()
            return memory["information"]
        return None
    
    def retrieve_procedural_memory(self, procedure: str) -> Optional[Dict[str, Any]]:
        """Retrieve procedural memory"""
        procedure_lower = procedure.lower()
        
        for memory in self.memories["procedural"]:
            proc = memory.get("procedure", "")
            if procedure_lower in proc.lower():
                memory["access_count"] = memory.get("access_count", 0) + 1
                memory["last_accessed"] = get_timestamp()
                self._save_memories()
                return memory
        
        return None
    
    def search_memories(self, query: str, memory_types: Optional[List[str]] = None) -> Dict[str, List[Dict[str, Any]]]:
        """Search across all memory types"""
        if memory_types is None:
            memory_types = ["episodic", "semantic", "procedural"]
        
        results = {}
        query_lower = query.lower()
        
        if "episodic" in memory_types:
            results["episodic"] = self.retrieve_episodic_memories(query, limit=10)
        
        if "semantic" in memory_types:
            semantic_results = []
            for concept, memory in self.memories["semantic"].items():
                if query_lower in concept.lower() or query_lower in str(memory["information"]).lower():
                    semantic_results.append({"concept": concept, "information": memory["information"]})
            results["semantic"] = semantic_results[:10]
        
        if "procedural" in memory_types:
            procedural_results = []
            for memory in self.memories["procedural"]:
                proc = memory.get("procedure", "")
                if query_lower in proc.lower():
                    procedural_results.append(memory)
            results["procedural"] = procedural_results[:10]
        
        return results
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get statistics about stored memories"""
        return {
            "episodic_count": len(self.memories.get("episodic", [])),
            "semantic_count": len(self.memories.get("semantic", {})),
            "procedural_count": len(self.memories.get("procedural", [])),
            "last_updated": self.memories.get("last_updated")
        }

