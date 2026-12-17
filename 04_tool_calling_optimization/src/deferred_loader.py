"""
Deferred Tool Loader (Module 4)
------------------------------
Implements Section 13 from Context Engineering curriculum:
- Hybrid Tool Search: 0.6 * keyword_score + 0.4 * embedding_similarity
- Dynamic Tool Registry management to prevent baseline tool definition bloat
"""

import math
from typing import List, Dict, Any

def simple_word_tokenizer(text: str) -> set:
    """Extracts lower-case alphanumeric tokens for keyword matching."""
    import re
    return set(re.findall(r'\b\w+\b', text.lower()))

def calculate_jaccard_keyword_score(query: str, text: str) -> float:
    """Calculates keyword overlap similarity (Jaccard index)."""
    q_tokens = simple_word_tokenizer(query)
    t_tokens = simple_word_tokenizer(text)
    if not q_tokens or not t_tokens:
        return 0.0
    intersection = q_tokens.intersection(t_tokens)
    union = q_tokens.union(t_tokens)
    return len(intersection) / len(union)

def mock_embedding(text: str, dim: int = 16) -> List[float]:
    """Generates a deterministic pseudo-embedding vector for text."""
    tokens = simple_word_tokenizer(text)
    vec = [0.0] * dim
    for token in tokens:
        idx = sum(ord(c) for c in token) % dim
        vec[idx] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]

def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculates cosine similarity between two vector lists."""
    dot = sum(v1 * v2 for v1, v2 in zip(vec1, vec2))
    return max(0.0, min(1.0, dot))

class DeferredToolRegistry:
    def __init__(self, tool_definitions: List[Dict[str, Any]]):
        self.all_tools = {tool["name"]: tool for tool in tool_definitions}
        self.active_tool_names = {"search_tools"}  # Always keep search_tools active
        
        # Precompute embeddings for tool descriptions
        self.tool_embeddings = {}
        for name, tool in self.all_tools.items():
            text = f"{tool['name']} {tool['description']}"
            self.tool_embeddings[name] = mock_embedding(text)

    def search_tools(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        """
        Hybrid Tool Search: 0.6 * keyword + 0.4 * embedding similarity.
        Loads top matching tools into active registry.
        """
        query_vec = mock_embedding(query)
        scored_tools = []

        for name, tool in self.all_tools.items():
            if name == "search_tools":
                continue
            
            tool_text = f"{tool['name']} {tool['description']}"
            kw_score = calculate_jaccard_keyword_score(query, tool_text)
            emb_score = cosine_similarity(query_vec, self.tool_embeddings[name])
            
            # Course formula: 0.6 * keyword + 0.4 * embedding
            hybrid_score = (0.6 * kw_score) + (0.4 * emb_score)
            scored_tools.append((name, hybrid_score, tool))

        # Sort descending by hybrid score
        scored_tools.sort(key=lambda x: x[1], reverse=True)
        top_hits = scored_tools[:top_k]

        # Add discovered tools to active registry
        for name, score, tool in top_hits:
            self.active_tool_names.add(name)

        return [tool for name, score, tool in top_hits]

    def get_active_tool_schemas(self) -> List[Dict[str, Any]]:
        """Returns schemas for currently loaded tools only."""
        return [self.all_tools[name] for name in self.active_tool_names if name in self.all_tools]

# Core schema for initial search_tools meta-tool
SEARCH_TOOLS_SCHEMA = {
    "name": "search_tools",
    "description": "Searches for and loads additional tool schemas based on intent query.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query matching required tool capabilities"}
        },
        "required": ["query"]
    }
}
