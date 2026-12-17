"""
Mem0 Engineering Layer (Module 6)
---------------------------------
Implements multi-tier memory taxonomy:
- [SEMANTIC]: Durable facts about the user/system -> System Instruction
- [PROCEDURAL]: Operational rules and guidelines -> System Instruction
- [EPISODIC]: Time-stamped event history -> User Prompt via Vector Search

Includes fact deduplication and conflict state resolution.
"""

from typing import Dict, List, Any, Optional
import datetime
import math

def mock_cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)

class CustomMemoryLayer:
    def __init__(self):
        # Semantic Store: Key-Value map for active facts (handles state updates)
        self.semantic_store: Dict[str, str] = {}
        # Procedural Store: Key-Value map for operational preferences/rules
        self.procedural_store: Dict[str, str] = {}
        # Episodic Store: Time-stamped event log entries
        self.episodic_store: List[Dict[str, Any]] = []

    def upsert_semantic_fact(self, key: str, value: str):
        """Updates or inserts a semantic fact, resolving state conflicts."""
        self.semantic_store[key.lower()] = value

    def upsert_procedural_rule(self, key: str, rule: str):
        """Updates or inserts an operational rule/preference."""
        self.procedural_store[key.lower()] = rule

    def add_episodic_event(self, event_text: str, tags: Optional[List[str]] = None):
        """Adds a time-stamped episodic event."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "timestamp": timestamp,
            "event": event_text,
            "tags": tags or []
        }
        self.episodic_store.append(entry)

    def extract_and_store_from_turn(self, user_msg: str):
        """Simulates LLM memory extraction from user turns."""
        user_lower = user_msg.lower()
        if "live in" in user_lower or "moved to" in user_lower:
            if "moved to bangalore" in user_lower:
                self.upsert_semantic_fact("location", "Bangalore")
            elif "live in delhi" in user_lower:
                self.upsert_semantic_fact("location", "Delhi")
        
        if "role is" in user_lower or "work as" in user_lower:
            if "context engineer" in user_lower:
                self.upsert_semantic_fact("role", "Context Engineer")

        if "always respond in" in user_lower or "prefer bullet" in user_lower:
            self.upsert_procedural_rule("formatting", "Always use concise bullet points.")
        if "never include" in user_lower or "no preamble" in user_lower:
            self.upsert_procedural_rule("style", "Skip introductory preambles.")

        # Log turn as episodic event
        self.add_episodic_event(f"User discussed: {user_msg[:60]}...")

    def get_system_memory_context(self) -> str:
        """Assembles Semantic and Procedural memories for System Instruction."""
        if not self.semantic_store and not self.procedural_store:
            return ""

        lines = ["<user_memory>"]
        if self.semantic_store:
            lines.append("  <semantic_facts>")
            for k, v in self.semantic_store.items():
                lines.append(f"    <fact key=\"{k}\">{v}</fact>")
            lines.append("  </semantic_facts>")
        
        if self.procedural_store:
            lines.append("  <procedural_rules>")
            for k, v in self.procedural_store.items():
                lines.append(f"    <rule key=\"{k}\">{v}</rule>")
            lines.append("  </procedural_rules>")
        lines.append("</user_memory>")
        return "\n".join(lines)

    def search_episodic_memory(self, query: str, top_k: int = 2) -> str:
        """Retrieves relevant episodic events for User Prompt injection."""
        if not self.episodic_store:
            return ""
        
        # Simulating keyword match hits
        query_words = set(query.lower().split())
        scored = []
        for item in self.episodic_store:
            event_words = set(item["event"].lower().split())
            overlap = len(query_words.intersection(event_words))
            scored.append((overlap, item))
        
        scored.sort(key=lambda x: x[0], reverse=True)
        top_hits = [item for score, item in scored[:top_k] if score > 0]
        
        if not top_hits:
            return ""

        lines = ["<episodic_history>"]
        for hit in top_hits:
            lines.append(f"  <event timestamp=\"{hit['timestamp']}\">{hit['event']}</event>")
        lines.append("</episodic_history>")
        return "\n".join(lines)
