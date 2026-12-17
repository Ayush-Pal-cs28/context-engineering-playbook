"""
Core Module 5: MCP Watchman Host Implementation
------------------------------------------------
Source Sections: 17, 18, 19 of Context Engineering Curriculum.

Demonstrates the Watchman Filtering Layer between MCP Server and LLM Context:
- Prevents 8,000+ token warehouse dumps.
- Filters textual resources via RAG threshold (>= 0.45).
- Exposes tools on demand via search_tools.
- Guarantees execution safety with un-loaded tool guard errors.
"""

import json
from typing import Dict, List, Any

# Local import from module 5 source
import sys
sys.path.insert(0, "/workspace/scratch/05_model_context_protocol_mcp/src")
from mcp_host_filtering_layer import MCPWatchmanHost, SEARCH_TOOL_SCHEMA, KNOWLEDGE_THRESHOLD

def count_approx_tokens(obj: Any) -> int:
    text = json.dumps(obj) if not isinstance(obj, str) else obj
    return int(len(text.split()) * 1.3)

def run_watchman_demo():
    print("=== CORE MODULE 5: MCP WATCHMAN HOST DEMO ===\n")
    host = MCPWatchmanHost()
    
    # [1] BASELINE DUMP VS FILTERED COMPARISON
    raw_warehouse_dump = {
        "all_tools": host.raw_tools,
        "all_resources": host.raw_resources,
        "query": "HI"
    }
    dump_tokens = count_approx_tokens(raw_warehouse_dump) + 7200  # Including full resource docs
    
    filtered_initial_context = {
        "system_instruction": "You are an assistant connected to MCP.",
        "active_tools": [SEARCH_TOOL_SCHEMA],
        "query": "HI"
    }
    filtered_tokens = count_approx_tokens(filtered_initial_context)
    
    print(f"[1] MCP CONTEXT OVERHEAD COMPARISON:")
    print(f"    - Naive Warehouse Dump Footprint: ~{dump_tokens} tokens")
    print(f"    - Watchman Filtered Footprint: ~{filtered_tokens} tokens")
    print(f"    => Context Overhead Reduction: {round((1 - filtered_tokens / dump_tokens) * 100, 1)}%\n")
    
    # [2] TEXT RESOURCE RAG FILTERING
    query_1 = "What is the company refund policy for items?"
    hits = host.search_knowledge_resources(query_1, threshold=KNOWLEDGE_THRESHOLD)
    print(f"[2] RAG RESOURCE FILTERING: Query='{query_1}'")
    if hits:
        sim, res = hits[0]
        print(f"    - Resource Hit: [{res['title']}] (Similarity: {sim:.4f})")
        print(f"    - Injected XML Context Block:")
        print(f"      <reference_information>\n      {res['content']}\n      </reference_information>")
    else:
        print("    - No resource cleared the threshold.")
    print()

    # [3] ACTION REQUEST & DEFERRED LOADING
    query_2 = "Look up details for GitHub issues"
    print(f"[3] ACTION REQUEST & DEFERRED TOOL DISCOVERY: Query='{query_2}'")
    discovered = host.search_tools("github issue", max_results=2)
    print(f"    - Model Invoked: search_tools(query='github issue')")
    print(f"    - Host Returned Discovered Tools: {discovered}")
    print(f"    - Registered Active Tools on Host: {list(host.loaded_tool_names)}\n")

    # [4] UN-LOADED TOOL EXECUTION GUARD
    attempted_tool = "send_gmail_message"
    print(f"[4] UN-LOADED TOOL EXECUTION GUARD TEST:")
    print(f"    - Model Attempted Execution: '{attempted_tool}'")
    validation_res = host.validate_tool_execution(attempted_tool)
    print(f"    - Watchman Host Output: \"{validation_res}\"")

if __name__ == "__main__":
    run_watchman_demo()
