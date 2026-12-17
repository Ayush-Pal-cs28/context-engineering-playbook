"""
Module 2 Experiment: Wall of Text vs. Structured XML & KV Cache Prefix Profiler
--------------------------------------------------------------------------------
Demonstrates:
1. "Wall of Text" construction vs. Tagged XML Partitioning
2. KV Cache Prefix Alignment: Measuring cache-hit character count when dynamic data 
   is placed at the TOP vs. at the BOTTOM.
"""

import hashlib
import json

# Sample Data Elements
STATIC_SYSTEM_INSTRUCTION = (
    "You are a Senior Context Engineer. Follow strict grounding rules and answer "
    "using only the provided reference documents."
)

STATIC_TOOL_SCHEMAS = [
    {"name": "fetch_document", "description": "Fetches documentation by ID"},
    {"name": "search_vector_db", "description": "Queries embedding store"}
]

RETRIEVED_CHUNKS_TURN_1 = [
    "Doc 1: Context engineering optimizes prompt structures and KV cache alignment.",
    "Doc 2: XML tags prevent instruction-data conflation."
]

RETRIEVED_CHUNKS_TURN_2 = [
    "Doc 3: Changing top-level system prompts invalidates the entire downstream KV cache."
]

USER_QUERY = "How do XML tags prevent context rot?"

def construct_wall_of_text(retrieved_chunks, query):
    """Unstructured concatenation forming a 'wall of text'."""
    raw_blob = (
        STATIC_SYSTEM_INSTRUCTION + " " +
        json.dumps(STATIC_TOOL_SCHEMAS) + " " +
        " ".join(retrieved_chunks) + " " +
        query
    )
    return raw_blob

def construct_xml_structured(retrieved_chunks, query):
    """Structured partitioning with explicit XML containers."""
    xml_doc = (
        f"<system_instruction>\n{STATIC_SYSTEM_INSTRUCTION}\n</system_instruction>\n\n"
        f"<tool_schemas>\n{json.dumps(STATIC_TOOL_SCHEMAS, indent=2)}\n</tool_schemas>\n\n"
        f"<retrieved_documentation>\n"
    )
    for idx, chunk in enumerate(retrieved_chunks, 1):
        xml_doc += f'  <document index="{idx}">\n    {chunk}\n  </document>\n'
    xml_doc += f"</retrieved_documentation>\n\n<user_question>\n{query}\n</user_question>"
    return xml_doc

def compute_kv_cache_prefix_match(prompt_turn_1: str, prompt_turn_2: str) -> tuple[int, float]:
    """Calculates the matching prefix character length before cache breaks."""
    min_len = min(len(prompt_turn_1), len(prompt_turn_2))
    match_len = 0
    for i in range(min_len):
        if prompt_turn_1[i] == prompt_turn_2[i]:
            match_len += 1
        else:
            break
    hit_ratio = (match_len / len(prompt_turn_1)) * 100
    return match_len, hit_ratio

def run_experiment():
    print("=== MODULE 2 EXPERIMENT: PROMPT STRUCTURING & KV CACHE PROFILER ===")
    
    # 1. Compare Wall of Text vs XML Structure
    wot = construct_wall_of_text(RETRIEVED_CHUNKS_TURN_1, USER_QUERY)
    xml_prompt = construct_xml_structured(RETRIEVED_CHUNKS_TURN_1, USER_QUERY)
    
    print(f"\n[1] Wall of Text Length: {len(wot)} chars")
    print(f"[1] XML Prompt Length: {len(xml_prompt)} chars (with explicit delimiters)")
    print("\n--- Sample XML Prompt Preview ---")
    print(xml_prompt[:350] + "\n...")
    
    # 2. KV Cache Ordering Experiment: Dynamic Top vs. Static Top (Cache-Friendly)
    print("\n[2] BENCHMARKING KV CACHE ORDERING")
    
    # BAD ORDER: Dynamic RAG content at the TOP
    bad_turn_1 = " ".join(RETRIEVED_CHUNKS_TURN_1) + "\n" + STATIC_SYSTEM_INSTRUCTION
    bad_turn_2 = " ".join(RETRIEVED_CHUNKS_TURN_2) + "\n" + STATIC_SYSTEM_INSTRUCTION
    bad_match, bad_ratio = compute_kv_cache_prefix_match(bad_turn_1, bad_turn_2)
    
    # GOOD ORDER: Static System Instruction at the TOP, Dynamic RAG at the BOTTOM
    good_turn_1 = STATIC_SYSTEM_INSTRUCTION + "\n" + " ".join(RETRIEVED_CHUNKS_TURN_1)
    good_turn_2 = STATIC_SYSTEM_INSTRUCTION + "\n" + " ".join(RETRIEVED_CHUNKS_TURN_2)
    good_match, good_ratio = compute_kv_cache_prefix_match(good_turn_1, good_turn_2)
    
    print(f"  ❌ Bad Ordering (Dynamic Top):  Prefix Match = {bad_match} chars ({bad_ratio:.1f}% Cache Reuse)")
    print(f"  ✅ Good Ordering (Static Top): Prefix Match = {good_match} chars ({good_ratio:.1f}% Cache Reuse)")
    print("=> Placing static elements first protects the KV cache prefix across turns!\n")

if __name__ == "__main__":
    run_experiment()
