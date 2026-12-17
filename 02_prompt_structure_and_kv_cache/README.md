# Module 2: Prompt Structuring & KV Caching

## 1. Structuring the User Prompt Section & The "Wall of Text" Problem

The **user prompt section** in production AI applications is not just the user's raw query—it is a composite container holding conversation history, retrieved RAG documents, tool outputs, long-term memories, and the query itself [2].

When these distinct data types are concatenated as plain, unstructured stream without boundaries, it creates a **"Wall of Text"** [3, 4].

### The 5 Failure Modes of a Wall of Text
1. **Semantic Contamination**: Adjacent, unrelated text blocks bleed into one another during self-attention calculation [4, 8].
2. **Instruction-Data Conflation**: The LLM fails to distinguish between operational rules (how to act) and passive reference data (what to read) [4, 8].
3. **Impaired Target Retrieval**: The system cannot direct the LLM to ground answers exclusively in a specific subsection [4, 8].
4. **Pattern Recognition Failure**: Ambiguity in few-shot prompting input/output boundaries [8].
5. **Attention Dilution**: Critical tokens share a fixed self-attention budget with irrelevant background noise, leading to context rot [4, 8].

---

## 2. The Solution: Delimiters & XML Tagging

**Delimiters** act as digital fences that partition context into explicit containers [5]. XML tags (e.g., `<retrieved_documentation>`, `<user_memory>`) are the industry standard (~90% usage share) recommended by Anthropic, OpenAI, and Google [6, 7].

### Why XML Tags Work
LLMs are pre-trained on vast code and markup corpora [7]. Structural tags (`<...>`, `#`) are recognized as high-significance boundary tokens, pulling focused self-attention and eliminating semantic bleeding [7, 8].

### Canonical RAG Prompt Structure
```xml
<user_memory>
  <!-- Long-term facts and user preferences -->
</user_memory>

<conversation_summary>
  <!-- Concise summary of prior interaction turns -->
</conversation_summary>

<retrieved_documentation>
  <document index="1" title="HR Policy">
    <!-- Retrieved chunk 1 -->
  </document>
</retrieved_documentation>

<user_question>
  <!-- Immediate query to answer -->
</user_question>
```

---

## 3. KV Caching: Mechanics & Placement Strategy

### How KV Caching Works
The self-attention mechanism computes Query ($Q$), Key ($K$), and Value ($V$) vectors for every token [13, 14]. Without caching, generating the $N$-th token requires recomputing $K$ and $V$ for all $N-1$ prior tokens from scratch [14]. **KV Caching** stores calculated Key and Value vectors in memory, recomputing only the newly added token's vectors [15, 16].

### The Sequential Cache-Breaking Rule
A KV cache is **strictly sequential and positional** [22]. If a single character changes at index $P$ in the context stream, the cache is invalidated from index $P$ onward [22, 31].

```
[System Instruction (Static)]  --> CACHED (Reused)
[Tool Schemas (Static)]       --> CACHED (Reused)
--------------------------------- CACHE BREAK POINT ---------------------------------
[Dynamic RAG Context]         --> RECOMPUTED FRESH
[User Query]                  --> RECOMPUTED FRESH
```

### The Golden Rule of Cache-Friendly Prompt Ordering
To maximize KV cache hit ratios:
1. **Top (Persistent / Static)**: System instructions, long-term static facts, tool schemas [23, 25].
2. **Bottom (Dynamic)**: Conversation history, newly retrieved RAG chunks, current user query [23, 25].

> **Warning**: Never inject dynamic variables (like timestamps or changing user state) into the System Instruction or the top of the prompt—doing so invalidates the cache for the entire request [24, 25, 31].
