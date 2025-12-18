"""
Knowledge Graph module - Manages structured knowledge relationships
"""
import logging
from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime
from collections import defaultdict

from config import SDKConfig
from utils import save_json, load_json, get_timestamp, hash_string

logger = logging.getLogger(__name__)

class KnowledgeGraph:
    """Manages knowledge as a graph structure with entities and relationships"""
    
    def __init__(self, config: SDKConfig):
        self.config = config
        self.graph_file = config.data_dir / "knowledge_graph.json"
        self.entities: Dict[str, Dict[str, Any]] = {}
        self.relationships: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.entity_types: Set[str] = set()
        self.relationship_types: Set[str] = set()
        self._load_graph()
    
    def _load_graph(self):
        """Load knowledge graph from storage"""
        data = load_json(self.graph_file)
        if data:
            self.entities = data.get("entities", {})
            self.relationships = defaultdict(list, data.get("relationships", {}))
            self.entity_types = set(data.get("entity_types", []))
            self.relationship_types = set(data.get("relationship_types", []))
    
    def _save_graph(self):
        """Save knowledge graph to storage"""
        data = {
            "entities": self.entities,
            "relationships": dict(self.relationships),
            "entity_types": list(self.entity_types),
            "relationship_types": list(self.relationship_types),
            "last_updated": get_timestamp()
        }
        save_json(self.graph_file, data)
    
    def add_entity(
        self,
        entity_id: str,
        entity_type: str,
        properties: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Add or update an entity in the graph"""
        logger.info(f"Adding entity: {entity_id} ({entity_type})")
        
        if entity_id not in self.entities:
            self.entities[entity_id] = {
                "id": entity_id,
                "type": entity_type,
                "properties": {},
                "metadata": {},
                "created_at": get_timestamp(),
                "updated_at": get_timestamp()
            }
        
        self.entities[entity_id]["properties"].update(properties)
        if metadata:
            self.entities[entity_id]["metadata"].update(metadata)
        self.entities[entity_id]["updated_at"] = get_timestamp()
        self.entity_types.add(entity_type)
        
        self._save_graph()
    
    def add_relationship(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str,
        properties: Optional[Dict[str, Any]] = None,
        bidirectional: bool = False
    ):
        """Add a relationship between entities"""
        logger.info(f"Adding relationship: {source_id} --{relationship_type}--> {target_id}")
        
        if source_id not in self.entities or target_id not in self.entities:
            logger.warning(f"One or both entities not found: {source_id}, {target_id}")
            return
        
        relationship = {
            "source": source_id,
            "target": target_id,
            "type": relationship_type,
            "properties": properties or {},
            "created_at": get_timestamp()
        }
        
        self.relationships[source_id].append(relationship)
        self.relationship_types.add(relationship_type)
        
        if bidirectional:
            reverse_relationship = relationship.copy()
            reverse_relationship["source"] = target_id
            reverse_relationship["target"] = source_id
            self.relationships[target_id].append(reverse_relationship)
        
        self._save_graph()
    
    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get an entity by ID"""
        return self.entities.get(entity_id)
    
    def get_related_entities(
        self,
        entity_id: str,
        relationship_type: Optional[str] = None,
        max_depth: int = 1
    ) -> List[Dict[str, Any]]:
        """Get entities related to a given entity"""
        if entity_id not in self.entities:
            return []
        
        related = []
        visited = {entity_id}
        
        def traverse(current_id: str, depth: int):
            if depth > max_depth:
                return
            
            for rel in self.relationships.get(current_id, []):
                if relationship_type and rel["type"] != relationship_type:
                    continue
                
                target_id = rel["target"]
                if target_id not in visited:
                    visited.add(target_id)
                    if target_id in self.entities:
                        related.append({
                            "entity": self.entities[target_id],
                            "relationship": rel,
                            "depth": depth
                        })
                        if depth < max_depth:
                            traverse(target_id, depth + 1)
        
        traverse(entity_id, 1)
        return related
    
    def find_entities(
        self,
        entity_type: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Find entities by type and/or properties"""
        results = []
        
        for entity_id, entity in self.entities.items():
            if entity_type and entity.get("type") != entity_type:
                continue
            
            if properties:
                matches = True
                for key, value in properties.items():
                    if key not in entity.get("properties", {}) or entity["properties"][key] != value:
                        matches = False
                        break
                if not matches:
                    continue
            
            results.append(entity)
        
        return results
    
    def get_entity_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5
    ) -> Optional[List[Dict[str, Any]]]:
        """Find shortest path between two entities"""
        if source_id not in self.entities or target_id not in self.entities:
            return None
        
        if source_id == target_id:
            return [{"entity": self.entities[source_id], "depth": 0}]
        
        # BFS to find shortest path
        queue = [(source_id, [])]
        visited = {source_id}
        
        while queue:
            current_id, path = queue.pop(0)
            
            if len(path) >= max_depth:
                continue
            
            for rel in self.relationships.get(current_id, []):
                next_id = rel["target"]
                
                if next_id == target_id:
                    return path + [
                        {"entity": self.entities[current_id], "relationship": rel},
                        {"entity": self.entities[target_id], "depth": len(path) + 1}
                    ]
                
                if next_id not in visited and next_id in self.entities:
                    visited.add(next_id)
                    queue.append((next_id, path + [
                        {"entity": self.entities[current_id], "relationship": rel}
                    ]))
        
        return None
    
    def extract_entities_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities from text (simplified NER)"""
        # Placeholder for actual NER implementation
        # In production, would use spaCy, NLTK, or transformer models
        
        entities = []
        words = text.split()
        
        # Simple pattern matching (would be replaced with proper NER)
        # Look for capitalized words, dates, numbers, etc.
        
        return entities
    
    def build_graph_from_interactions(self, interactions: List[Dict[str, Any]]):
        """Build knowledge graph from interaction history"""
        logger.info(f"Building knowledge graph from {len(interactions)} interactions...")
        
        user_entity_id = "user"
        self.add_entity(user_entity_id, "person", {"name": "User"})
        
        for interaction in interactions:
            user_input = interaction.get("user_input", "")
            response = interaction.get("assistant_response", "")
            context = interaction.get("context", {})
            
            # Extract entities and relationships (simplified)
            # In production, would use proper NLP techniques
            
            timestamp = interaction.get("timestamp", get_timestamp())
            interaction_id = f"interaction_{hash_string(timestamp)}"
            
            self.add_entity(
                interaction_id,
                "interaction",
                {
                    "user_input": user_input[:100],  # Truncate
                    "response": response[:100],
                    "timestamp": timestamp
                }
            )
            
            self.add_relationship(
                user_entity_id,
                interaction_id,
                "has_interaction",
                {"timestamp": timestamp}
            )
        
        self._save_graph()
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """Get statistics about the knowledge graph"""
        relationship_counts = defaultdict(int)
        for rels in self.relationships.values():
            for rel in rels:
                relationship_counts[rel["type"]] += 1
        
        entity_type_counts = defaultdict(int)
        for entity in self.entities.values():
            entity_type_counts[entity.get("type", "unknown")] += 1
        
        return {
            "total_entities": len(self.entities),
            "total_relationships": sum(len(rels) for rels in self.relationships.values()),
            "entity_types": dict(entity_type_counts),
            "relationship_types": dict(relationship_counts),
            "entity_types_count": len(self.entity_types),
            "relationship_types_count": len(self.relationship_types)
        }
    
    def query_graph(
        self,
        query: str,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """Query the knowledge graph"""
        query_lower = query.lower()
        results = []
        
        # Search in entity properties
        for entity_id, entity in self.entities.items():
            properties = entity.get("properties", {})
            for key, value in properties.items():
                if query_lower in str(value).lower():
                    results.append({
                        "type": "entity",
                        "entity": entity,
                        "match_field": key
                    })
                    break
        
        # Search in relationships
        for source_id, rels in self.relationships.items():
            for rel in rels:
                if query_lower in rel.get("type", "").lower():
                    results.append({
                        "type": "relationship",
                        "relationship": rel,
                        "source_entity": self.entities.get(source_id),
                        "target_entity": self.entities.get(rel["target"])
                    })
        
        return results[:max_results]

