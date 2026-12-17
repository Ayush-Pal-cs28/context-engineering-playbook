"""
Threshold Compactor & Dual Pipeline Engine (Module 7)
-----------------------------------------------------
Implements Layer 2 lossy compaction:
- Monitors context token footprint against COMPACT_THRESHOLD
- Triggers dual-branch pipeline:
  Branch A: Memory Extraction on RAW messages (never from summaries)
  Branch B: History Summarization and compaction into <conversation_summary>
"""

from typing import List, Dict, Any, Tuple

class ThresholdCompactor:
    def __init__(self, token_threshold: int = 500, recent_window_size: int = 2):
        self.token_threshold = token_threshold
        self.recent_window_size = recent_window_size

    def estimate_tokens(self, messages: List[Dict[str, Any]]) -> int:
        """Approximates total tokens across message history."""
        total_words = 0
        for msg in messages:
            content = msg.get("content", "")
            total_words += len(str(content).split())
        return int(total_words * 1.3)

    def should_compact(self, messages: List[Dict[str, Any]]) -> bool:
        return self.estimate_tokens(messages) >= self.token_threshold

    def run_dual_compaction(
        self, 
        messages: List[Dict[str, Any]], 
        memory_layer: Any
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Executes dual-branch compaction:
        1. Extract memory facts from RAW old messages.
        2. Summarize old messages into a single <conversation_summary> block.
        """
        if not self.should_compact(messages):
            return messages, {"compacted": False, "reason": "Under threshold"}

        before_tokens = self.estimate_tokens(messages)
        
        # Keep last `recent_window_size` turns intact
        cutoff = max(1, len(messages) - self.recent_window_size)
        raw_old_messages = messages[:cutoff]
        recent_messages = messages[cutoff:]

        # BRANCH A: Extract memory facts strictly from RAW old messages
        for msg in raw_old_messages:
            if msg.get("role") == "user":
                memory_layer.extract_and_store_from_turn(msg.get("content", ""))

        # BRANCH B: Summarize raw old messages
        summary_lines = []
        for msg in raw_old_messages:
            role = msg.get("role", "user").capitalize()
            content = msg.get("content", "")[:80]
            summary_lines.append(f"- {role}: {content}...")

        summary_text = (
            "<conversation_summary>\n"
            "  <key_decisions_and_context>\n"
            + "\n".join(f"    {line}" for line in summary_lines) + "\n"
            "  </key_decisions_and_context>\n"
            "</conversation_summary>"
        )

        compacted_history = [
            {"role": "system_summary", "content": summary_text}
        ] + recent_messages

        after_tokens = self.estimate_tokens(compacted_history)

        stats = {
            "compacted": True,
            "before_tokens": before_tokens,
            "after_tokens": after_tokens,
            "tokens_saved": before_tokens - after_tokens,
            "reduction_percent": round((1 - (after_tokens / before_tokens)) * 100, 2)
        }

        return compacted_history, stats
