# Module 6: Memory Management Systems

## 1. Overview & Core Taxonomy
LLMs are stateless functions. Short-term memory (conversation buffers) is ephemeral, thread-bound, and expires when context windows overflow. **Long-Term Memory (LTM)** provides cross-session persistence by categorizing information into three distinct taxonomies:

| Memory Taxonomy | Description | Primary Storage Format | Injection Location |
|---|---|---|---|
| `[SEMANTIC]` | Durable facts about the user, system, or entities (e.g., name, role, tech stack). | Dictionary / KV / JSON | **System Instruction** (Governance & State) |
| `[PROCEDURAL]` | Operational rules, preferences, and behavioural constraints (e.g., formatting styles, rules). | Dictionary / KV / JSON | **System Instruction** (Governance & Rules) |
| `[EPISODIC]` | Time-stamped event logs of past interactions or historical actions. | Vector Store (Embedding Index) | **User Prompt** (Supporting Evidence via Search) |

---

## 2. The 4-Step Memory Pipeline
1. **Creation / Extraction**: Extracting factual statements, procedural rules, or episodic events from raw user/assistant turns.
2. **Storage & Tagging**: Categorizing extracted items with explicit `[SEMANTIC]`, `[PROCEDURAL]`, or `[EPISODIC]` tags and updating storage.
3. **Retrieval**: Querying memory stores during context assembly (fetching system state and vector hits).
4. **Injection**: Routing semantic & procedural facts into `<user_memory>` inside System Instructions, and episodic hits into `<retrieved_memory>` inside the User Prompt.

---

## 3. Fact Deduplication & State Update Rule
Memory is not append-only. When conflicting facts arrive (e.g., "User lives in Delhi" followed by "User moved to Bangalore"), the Custom Mem0 Engineering Layer deduplicates and updates the state key, keeping only the active factual state to prevent context clashes.
