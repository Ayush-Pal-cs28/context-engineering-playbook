"""
MCP Host Filtering Layer ("The Watchman")
----------------------------------------
Source Sections: 17, 18, 19 of Context Engineering Curriculum.

Demonstrates:
1. Ingesting tools, resources, and prompts into Host memory without dumping into LLM context.
2. Deferred Tool Loading via search_tools with hybrid scoring (0.6 keyword + 0.4 embedding).
3. Text Resource RAG with minimum similarity threshold (KNOWLEDGE_THRESHOLD = 0.45).
4. Un-loaded tool execution guard ('ERROR: {name} is not loaded. Use search_tools first.').
"""

import math
from typing import Dict, List, Any, Tuple

KNOWLEDGE_THRESHOLD = 0.45

# --- MOCK MCP SERVER DATASTORE (Ingested by Host) ---

MOCK_MCP_TOOLS = [
    {"name": "fetch_github_issue", "description": "Fetches details of a GitHub issue by repository and issue number."},
    {"name": "create_github_pr", "description": "Creates a new pull request on a specified GitHub repository."},
    {"name": "query_notion_database", "description": "Queries a Notion database for pages matching specific filter conditions."},
    {"name": "append_notion_page", "description": "Appends block content to an existing Notion document page."},
    {"name": "send_gmail_message", "description": "Sends an email message to a specified recipient via Gmail API."},
    {"name": "list_gmail_drafts", "description": "Lists all saved draft emails in the user's Gmail mailbox."}
]

MOCK_MCP_RESOURCES = [
    {
        "uri": "resource://github/contributing_guide",
        "title": "GitHub Contributing Guidelines",
        "content": "All pull requests must pass unit tests and include a signed CLA before merging into main."
    },
    {
        "uri": "resource://company/refund_policy",
        "title": "Company Refund Policy",
        "content": "Items can be returned within 14 days of purchase with original receipt. Digital items are non-refundable."
    }
]

SEARCH_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_tools",
        "description": (
            "Search for tools that are not yet loaded into this conversation. "
            "Returns a list of matching tool names. Once returned, the tool becomes directly callable."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords describing needed capability."}
            },
            "required": ["query"]
        }
    }
}

# --- EMBEDDING & VECTOR HELPERS ---

def mock_embedding(text: str) -> List[float]:
    """Generates a normalized deterministic mock vector embedding for testing."""
    words = text.lower().split()
    vector = [0.0] * 16
    for idx, word in enumerate(words):
        for char in word:
            vector[ord(char) % 16] += 1.0
    norm = math.sqrt(sum(val ** 2 for val in vector)) or 1.0
    return [val / norm for val in vector]

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    return float(dot)

# --- MCP WATCHMAN HOST CLASS ---

class MCPWatchmanHost:
    def __init__(self):
        self.raw_tools = MOCK_MCP_TOOLS
        self.raw_resources = MOCK_MCP_RESOURCES
        
        # Precompute resource vector embeddings
        self.resource_embeddings = [
            (res, mock_embedding(f"{res['title']} {res['content']}"))
            for res in self.raw_resources
        ]
        
        # Active session state
        self.loaded_tool_names = set()
        
    def search_tools(self, query: str, max_results: int = 3) -> List[str]:
        """Hybrid search combining keyword overlap (0.6) and cosine similarity (0.4)."""
        query_words = set(query.lower().split())
        query_vec = mock_embedding(query)
        
        scored = []
        for tool in self.raw_tools:
            text = f"{tool['name']} {tool['description']}".lower()
            tool_words = set(text.split())
            
            # Keyword score
            overlap = len(query_words & tool_words)
            keyword_score = overlap / max(len(query_words), 1)
            
            # Embedding score
            tool_vec = mock_embedding(text)
            embed_score = cosine_similarity(query_vec, tool_vec)
            
            hybrid_score = (0.6 * keyword_score) + (0.4 * embed_score)
            scored.append((hybrid_score, tool["name"]))
            
        scored.sort(key=lambda x: x[0], reverse=True)
        top_names = [name for _, name in scored[:max_results]]
        
        # Register loaded tools into active host state
        for name in top_names:
            self.loaded_tool_names.add(name)
            
        return top_names

    def search_knowledge_resources(self, query: str, threshold: float = KNOWLEDGE_THRESHOLD) -> List[Tuple[float, Dict[str, str]]]:
        """RAG search over MCP resources enforcing minimum similarity score cutoff."""
        query_vec = mock_embedding(query)
        hits = []
        for res, res_vec in self.resource_embeddings:
            sim = cosine_similarity(query_vec, res_vec)
            if sim >= threshold:
                hits.append((sim, res))
        hits.sort(key=lambda x: x[0], reverse=True)
        return hits

    def validate_tool_execution(self, tool_name: str) -> str:
        """Guard against LLM invoking un-loaded MCP tools."""
        if tool_name == "search_tools":
            return "VALID_SEARCH"
        if tool_name in self.loaded_tool_names:
            return "EXECUTE"
        return f"ERROR: '{tool_name}' is not loaded. Use search_tools first."
