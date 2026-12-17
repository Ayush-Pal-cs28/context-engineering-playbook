# Module 7: Dual-Layer Context Compression

## 1. Overview & Strategy
As multi-turn conversations progress, context tokens grow rapidly, leading to increased latency, escalating costs, and context rot (attention dilution). **Dual-Layer Context Compression** applies a two-tiered defense:

```
Raw Conversation History
        │
        ▼
┌──────────────────────────────────────┐
│  Layer 1: Lossless Cleaning          │  --> Strips ANSI, borders, extra spaces (~33% savings)
└──────────────────────────────────────┘
        │
        ▼  (If Tokens > COMPACT_THRESHOLD)
┌──────────────────────────────────────┐
│  Layer 2: Lossy Compaction           │  --> Replaces old turns with structured summary (~70%+ savings)
└──────────────────────────────────────┘
```

---

## 2. Layer 1: Lossless Compression (`clean_context`)
Lossless cleaning removes structural noise with **zero information loss**:
* **ANSI Escape Codes**: Removes terminal coloring sequences (`\x1b[...m`).
* **Decorative ASCII Borders**: Removes line borders (`+---+`, `===`, `***`).
* **HTML/XML Formatting Noise**: Strips unneeded markup wrappers while preserving raw text content.
* **Excess Whitespace**: Normalizes multi-line breaks and leading/trailing blank spaces.

---

## 3. Layer 2: Lossy Compaction (`on_trigger`)
When token footprint exceeds a designated threshold (e.g., `COMPACT_THRESHOLD = 4000` tokens):
1. **Split History**: History is split into `system`, `old_messages`, and `recent_messages` (keeping last 2–3 turns intact).
2. **Summarize Old Turns**: `old_messages` are condensed into a structured `<conversation_summary>`.
3. **Reset Context**: History is replaced with `[Summary Block] + [Recent Messages]`.

---

## 4. The Golden Rule of Memory & Compaction
> **NEVER extract long-term memory from a compressed summary.**
> Summarization discards subtle nuances, dates, and exact values. Memory extraction (`create_memory`) and summarization (`create_summary`) MUST execute in parallel on the **raw uncompressed messages** before compaction occurs.
