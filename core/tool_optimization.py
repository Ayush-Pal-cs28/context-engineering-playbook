"""
Core Context Optimization Engine (Module 4)
-------------------------------------------
Implements:
1. Deferred Tool Loading (0.6 keyword + 0.4 embedding)
2. Tool Result Shaping (JSON -> CSV & field pruning)
Demonstrates baseline token overhead reduction on Ollama / local LLM context.
"""

import json
import sys
import os
from typing import List, Dict, Any

# Add src path dynamically
src_path = os.path.join(os.path.dirname(__file__), "..", "04_tool_calling_optimization", "src")
if src_path not in sys.path:
    sys.path.insert(0, os.path.abspath(src_path))

from deferred_loader import DeferredToolRegistry, SEARCH_TOOLS_SCHEMA
from tool_result_shapers import json_to_csv, filter_tool_payload

LARGE_TOOL_SUITE = [
    SEARCH_TOOLS_SCHEMA,
    {
        "name": "book_flight",
        "description": "Books airline flight tickets given departure, destination, and date.",
        "parameters": {"type": "object", "properties": {"origin": {"type": "string"}, "dest": {"type": "string"}}, "required": ["origin", "dest"]}
    },
    {
        "name": "check_flight_status",
        "description": "Checks real-time flight status and departure gates.",
        "parameters": {"type": "object", "properties": {"flight_no": {"type": "string"}}, "required": ["flight_no"]}
    },
    {
        "name": "search_hotels",
        "description": "Searches for hotel rooms and pricing by city and check-in date.",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}
    },
    {
        "name": "get_weather_forecast",
        "description": "Fetches 7-day weather forecasts for a target city.",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}
    },
    {
        "name": "query_customer_orders",
        "description": "Fetches raw customer e-commerce order records.",
        "parameters": {"type": "object", "properties": {"user_id": {"type": "integer"}}, "required": ["user_id"]}
    }
]

RAW_WEATHER_PAYLOAD = {
    "city": "Tokyo",
    "country": "Japan",
    "timestamp": 1735000000,
    "request_id": "req_998877665544332211",
    "meta": {"server_node": "ap-northeast-1a", "cache_hit": True, "latency_ms": 14},
    "temperature_celsius": 18.5,
    "humidity_pct": 62,
    "wind_speed_kmh": 12.4,
    "detailed_conditions": ["Partly Cloudy", "Mild breeze", "No precipitation expected"],
    "hourly_raw_logs": [{"hour": i, "temp": 18 + (i % 3)} for i in range(24)]
}

def approximate_tokens(obj: Any) -> int:
    """Approximates token count using text length heuristic."""
    text = json.dumps(obj) if not isinstance(obj, str) else obj
    return int(len(text.split()) * 1.3)

def run_context_optimization_demo():
    print("=== CORE TOOL OPTIMIZATION DEMO (MODULE 4) ===\n")
    
    registry = DeferredToolRegistry(LARGE_TOOL_SUITE)
    
    baseline_schemas = registry.get_active_tool_schemas()
    baseline_tokens = approximate_tokens(baseline_schemas)
    all_schemas_tokens = approximate_tokens(LARGE_TOOL_SUITE)
    
    print(f"[1] TOOL DEFINITIONS BASELINE OVERHEAD:")
    print(f"    - All 6 Tools Raw Schema Size: ~{all_schemas_tokens} tokens")
    print(f"    - Deferred Schema Size (search_tools only): ~{baseline_tokens} tokens")
    print(f"    => Token Reduction: {((all_schemas_tokens - baseline_tokens) / all_schemas_tokens) * 100:.1f}%\n")
    
    user_query = "Find me a hotel in Tokyo"
    print(f"[2] DEFERRED LOADING SEARCH: Query='{user_query}'")
    discovered = registry.search_tools("hotel city search", top_k=1)
    print(f"    - Discovered Tool: {[t['name'] for t in discovered]}")
    
    active_now = registry.get_active_tool_schemas()
    active_tokens = approximate_tokens(active_now)
    print(f"    - Active Tools Now: {[t['name'] for t in active_now]}")
    print(f"    - Active Schema Size: ~{active_tokens} tokens (still far leaner than all tools!)\n")

    print("[3] TOOL RESULT SHAPING (FIELD PRUNING & CSV):")
    raw_tokens = approximate_tokens(RAW_WEATHER_PAYLOAD)
    
    pruned = filter_tool_payload(RAW_WEATHER_PAYLOAD, keep_fields=["city", "temperature_celsius", "humidity_pct"])
    pruned_tokens = approximate_tokens(pruned)
    
    print(f"    - Raw Weather Payload Size: ~{raw_tokens} tokens")
    print(f"    - Pruned Payload Size: ~{pruned_tokens} tokens")
    print(f"    => Payload Token Savings: {((raw_tokens - pruned_tokens) / raw_tokens) * 100:.1f}%\n")
    
    tabular_json = [
        {"item": "Laptop", "price": 999.99, "qty": 1, "status": "Shipped"},
        {"item": "Mouse", "price": 25.50, "qty": 2, "status": "Delivered"},
        {"item": "Keyboard", "price": 75.00, "qty": 1, "status": "Pending"}
    ]
    csv_str = json_to_csv(tabular_json)
    json_toks = approximate_tokens(tabular_json)
    csv_toks = approximate_tokens(csv_str)
    
    print(f"    - Tabular Array JSON Size: ~{json_toks} tokens")
    print(f"    - Converted CSV Size: ~{csv_toks} tokens")
    print(f"    => Tabular CSV Savings: {((json_toks - csv_toks) / json_toks) * 100:.1f}%")

if __name__ == "__main__":
    run_context_optimization_demo()
