# Module 5: Model Context Protocol (MCP) & The Watchman Host

## 1. Executive Summary & Core Theory

### What is MCP?
The **Model Context Protocol (MCP)** is an open standard that connects AI applications (**Hosts**) to external services (**Servers**) exposing tools, textual resources, and prompts.

* **Host**: The client AI application (e.g., Claude Desktop, Ollama host script).
* **Server**: The external data/tool provider (e.g., GitHub, Notion, Filesystem, Google Drive).

### The Warehouse Dump Problem
MCP standardizes connection and discovery. However, a naive host implementation fetches all exposed tools, resources, and prompts during startup and dumps them into the LLM context window on the very first user turn.

| Scenario | Token Footprint | Impact |
| :--- | :--- | :--- |
| **"HI" prompt alone** | ~68 tokens | Clean baseline |
| **"HI" + MCP Tool Schemas** | ~709 tokens | Tool overhead (+641 tokens) |
| **"HI" + Tools + Resources + Prompts** | **8,040 tokens** | **Warehouse Context Dump** (+7,972 tokens) |

Connecting real-world enterprise MCP servers (e.g., GitHub + Notion + Gmail) can inject over **37,000 to 132,000 tokens** before the user even types a query.

---

## 2. The Watchman Host Filtering Layer Architecture

The solution to context pollution in MCP belongs strictly inside the **Host Application**, standing as a **"Watchman" filtering layer** between connected MCP servers and the LLM context window.

```
+-----------------------------------------------------------+
|                        MCP SERVER                         |
|  [Tools: 13]        [Resources: 7]        [Prompts: 4]    |
+-----------------------------------------------------------+
                              | (Ingest & Hold)
                              v
+-----------------------------------------------------------+
|                 HOST — FILTERING LAYER                    |
|                      ("The Watchman")                     |
|                                                           |
|  1. Tools Channel: Deferred Loading (search_tools only)   |
|  2. Text Channel:  RAG with Threshold (>= 0.45 cutoff)    |
|  3. Routing Rules: Input-Type Classification              |
|  4. Execution Guard: Block un-loaded tool attempts        |
+-----------------------------------------------------------+
                              | (Filtered Output)
                              v
+-----------------------------------------------------------+
|                    LLM CONTEXT WINDOW                     |
|              (Footprint: 530 - 1,200 tokens)              |
+-----------------------------------------------------------+
```

### The 4 Pillars of the Watchman Host:
1. **Deferred Loading for Tools**: Pass *only* the `search_tools` JSON schema to the model on Turn 1. Discover specific MCP tools on demand via hybrid scoring (`0.6 * keyword + 0.4 * embedding`).
2. **RAG with Similarity Threshold for Text**: Index MCP resources and prompts into an vector search store. Retrieve text chunks *only* if cosine similarity $\ge 0.45$.
3. **Input-Type Routing Rules**:
   * **Case 1 (Knowledge Query)**: Inject RAG block; model answers strictly from context.
   * **Case 2 (Action / Live Data)**: Model must call `search_tools` first before invoking server tools.
   * **Case 3 (Chit-Chat / General)**: Direct completion without tools or RAG blocks.
4. **Un-Loaded Tool Execution Guard**: Intercept hallucinated tool calls. If the model attempts to invoke a tool that has not been explicitly loaded via `search_tools`, return:
   `ERROR: '{name}' is not loaded. Use search_tools first.`

---

## 3. Verified Performance Metrics

| Metric | Raw MCP Dump | Watchman Host Filtered |
| :--- | :--- | :--- |
| **Initial Context Footprint** | 8,040+ tokens | **530 – 1,200 tokens** (~88% reduction) |
| **Tool Selection Accuracy** | 0% – 40% (bloated context) | **~85%** (focused schema) |
| **Context Pollution** | Severe (unrelated resources) | **Zero** (threshold filtered) |
