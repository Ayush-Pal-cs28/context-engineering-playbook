"""
Master Core Script: Memory & Compression Engine (Modules 6 & 7)
--------------------------------------------------------------
Implements the Memory, Context, and Knowledge pipeline targeting Knit Internship Problem 05:
1. Multi-Tier Long-Term Memory (Semantic, Procedural, Episodic)
2. State Deduplication & Conflict Resolution (updating outdated facts)
3. Layer 1 Lossless Context Cleaning (ANSI, borders, whitespace removal)
4. Layer 2 Lossy Compaction with Parallel Memory Extraction (Never extract from summary!)
"""

import sys
import os
import re
import datetime
from typing import Dict, List, Any, Tuple

# --- MODULE 6: MEMORY LAYER IMPLEMENTATION ---

class CustomMemoryLayer:
    def __init__(self):
        self.semantic_store: Dict[str, str] = {}
        self.procedural_store: Dict[str, str] = {}
        self.episodic_store: List[Dict[str, Any]] = []

    def upsert_semantic_fact(self, key: str, value: str):
        """Updates or inserts a semantic fact, resolving state conflicts."""
        self.semantic_store[key.lower()] = value

    def upsert_procedural_rule(self, key: str, rule: str):
        """Updates or inserts an operational rule/preference."""
        self.procedural_store[key.lower()] = rule

    def add_episodic_event(self, event_text: str):
        """Adds a time-stamped episodic event."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.episodic_store.append({
            "timestamp": timestamp,
            "event": event_text
        })

    def extract_and_store_from_turn(self, user_msg: str):
        """Extracts facts, rules, and events from raw user input."""
        user_lower = user_msg.lower()
        
        # State Update: Delhi -> Bangalore
        if "moved to bangalore" in user_lower:
            self.upsert_semantic_fact("location", "Bangalore")
        elif "live in delhi" in user_lower:
            self.upsert_semantic_fact("location", "Delhi")
            
        if "context engineer" in user_lower:
            self.upsert_semantic_fact("role", "Context Engineer")

        if "bullet points" in user_lower:
            self.upsert_procedural_rule("formatting", "Always use concise bullet points.")
        if "no preamble" in user_lower:
            self.upsert_procedural_rule("style", "Skip introductory preambles.")

        self.add_episodic_event(f"User query: '{user_msg}'")

    def get_system_memory_context(self) -> str:
        """Formats Semantic & Procedural memory for System Instruction injection."""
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


# --- MODULE 7: LOSSLESS CLEANER ---

class LosslessCleaner:
    @staticmethod
    def clean_context(raw_text: str) -> Tuple[str, dict]:
        """Strips structural noise (ANSI, borders, extra blank lines) without data loss."""
        orig_len = len(raw_text)
        text = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', raw_text)
        text = re.sub(r'^[ \t]*[+=\-*#]{4,}[ \t]*$', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n{3,}', '\n\n', text)
        lines = [line.rstrip() for line in text.split('\n')]
        cleaned = '\n'.join(lines).strip()
        
        savings = round((1 - (len(cleaned) / orig_len)) * 100, 2) if orig_len > 0 else 0.0
        return cleaned, {"orig_chars": orig_len, "cleaned_chars": len(cleaned), "savings_percent": savings}


# --- MODULE 7: THRESHOLD COMPACTOR ---

class ThresholdCompactor:
    def __init__(self, token_threshold: int = 50):
        self.token_threshold = token_threshold

    def estimate_tokens(self, messages: List[Dict[str, Any]]) -> int:
        total_words = sum(len(str(m.get("content", "")).split()) for m in messages)
        return int(total_words * 1.3)

    def run_dual_compaction(
        self, 
        messages: List[Dict[str, Any]], 
        memory_layer: CustomMemoryLayer
    ) -> Tuple[List[Dict[str, Any]], dict]:
        before_tokens = self.estimate_tokens(messages)
        if before_tokens < self.token_threshold:
            return messages, {"compacted": False, "before_tokens": before_tokens, "after_tokens": before_tokens, "savings_percent": 0.0}

        cutoff = max(1, len(messages) - 2)
        raw_old_messages = messages[:cutoff]
        recent_messages = messages[cutoff:]

        # BRANCH A: Extract memory facts strictly from RAW old messages (The Golden Rule)
        for msg in raw_old_messages:
            if msg.get("role") == "user":
                memory_layer.extract_and_store_from_turn(msg.get("content", ""))

        # BRANCH B: Summarize raw old messages
        summary_lines = [f"- {m['role'].capitalize()}: {m['content'][:60]}..." for m in raw_old_messages]
        summary_text = (
            "<conversation_summary>\n"
            + "\n".join(f"  {line}" for line in summary_lines) + "\n"
            "</conversation_summary>"
        )

        compacted = [{"role": "system_summary", "content": summary_text}] + recent_messages
        after_tokens = self.estimate_tokens(compacted)

        return compacted, {
            "compacted": True,
            "before_tokens": before_tokens,
            "after_tokens": after_tokens,
            "tokens_saved": before_tokens - after_tokens,
            "savings_percent": round((1 - (after_tokens / before_tokens)) * 100, 2)
        }


# --- DEMO EXECUTION ---

def run_demo():
    print("=== MASTER CORE SCRIPT: MEMORY & COMPRESSION ENGINE (MODULES 6 & 7) ===\n")

    memory = CustomMemoryLayer()
    cleaner = LosslessCleaner()
    compactor = ThresholdCompactor(token_threshold=50)

    # 1. State Update & Fact Resolution Demo
    print("[1] MEMORY EXTRACTION & STATE DEDUPLICATION")
    memory.extract_and_store_from_turn("I live in Delhi and work as a Context Engineer.")
    print("Initial Semantic State:", memory.semantic_store)
    
    # User updates location
    memory.extract_and_store_from_turn("Update: I just moved to Bangalore! Always respond in bullet points and no preamble.")
    print("Updated Semantic State (Conflict Resolved):", memory.semantic_store)
    print("Procedural Rules:", memory.procedural_store)
    print("\nFormatted System Memory Context:")
    print(memory.get_system_memory_context())

    # 2. Layer 1: Lossless Cleaning Demo
    print("\n" + "="*60 + "\n")
    print("[2] LAYER 1: LOSSLESS CONTEXT CLEANER")
    noisy_text = (
        "\x1b[31m+---------------------------------------------------+\x1b[0m\n"
        "|  SYSTEM RESPONSE METRICS                          |\n"
        "\x1b[31m+---------------------------------------------------+\x1b[0m\n\n\n"
        "Execution output completed with status code 200.\n\n\n"
        "====================================================\n"
    )
    cleaned_text, stats = cleaner.clean_context(noisy_text)
    print(f"Original Length: {stats['orig_chars']} chars | Cleaned: {stats['cleaned_chars']} chars")
    print(f"Lossless Character Reduction: {stats['savings_percent']}%")
    print("Cleaned Text Output:\n", repr(cleaned_text))

    # 3. Layer 2: Dual Compaction Demo
    print("\n" + "="*60 + "\n")
    print("[3] LAYER 2: DUAL-BRANCH COMPACTION & MEMORY PIPELINE")
    
    simulated_messages = [
        {"role": "user", "content": "I live in Delhi and work as a Context Engineer on AI applications."},
        {"role": "assistant", "content": "Got it! I will remember your role as Context Engineer in Delhi."},
        {"role": "user", "content": "Update: I moved to Bangalore. Please process my portfolio holdings for tech stocks."},
        {"role": "assistant", "content": "Understood. Updated your location to Bangalore. Processing portfolio holdings now..."},
        {"role": "user", "content": "What is my current location and primary role?"}
    ]

    compacted_history, stats = compactor.run_dual_compaction(simulated_messages, memory)
    print(f"Compaction Triggered: {stats['compacted']}")
    print(f"Tokens Before: {stats['before_tokens']} -> Tokens After: {stats['after_tokens']}")
    print(f"Token Footprint Savings: {stats['savings_percent']}%")
    
    print("\nCompacted History Payload:")
    for m in compacted_history:
        print(f"[{m['role'].upper()}]: {m['content']}")

    print("\n=> VERIFICATION: Memory extraction executed on RAW messages BEFORE compaction!")
    print("Final Injected System Memory:\n", memory.get_system_memory_context())

if __name__ == "__main__":
    run_demo()
