# Context Engineering Playbook⚡

---

## 📌 Executive Summary

Language Models are **stateless inference engines**. In multi-turn applications, state is maintained solely by re-supplying context on every turn. Without intentional context engineering, accumulated context causes token bloat, high latency, attention dilution, and the **Lost-in-the-Middle** context rot effect.

**Context Engineering** shifts focus from prompt wording to the intentional selection, structuring, and positioning of information supplied to an LLM.

This playbook provides a production-ready, benchmarked suite of 5 core execution pipelines and 7 modular reference implementations built around three primary pillars:
1. **Knowledge**: Structure-preserving loaders, KV cache-friendly ordering, and strict similarity threshold RAG.
2. **Context**: Deferred tool schema loading, CSV/field result shaping, programmatic execution sandboxes, and MCP host filtering.
3. **Memory & Compression**: Multi-tier long-term memory (Semantic, Episodic, Procedural), lossless regex cleaning, and parallel dual-branch compaction.

---

## 🏛️ Repository Architecture

```text
context-engineering-playbook/
├── README.md                          # Master guide & benchmark summary
├── requirements.txt                   # Python dependencies
├── 01_foundations/                    # Module 1: Foundational Theory & Baseline
│   ├── README.md                      # Core theory: 7 components, Kitchen analogy
│   ├── notes/prompt_vs_context_eng.md # SNR & Prompt vs Context Matrix
│   └── demos/portfolio_agent.py       # Unoptimized baseline demo & token tracking
├── 02_prompt_structure_and_kv_cache/  # Module 2: Prompt Structuring & KV Cache
│   ├── README.md                      # Failure modes of Wall of Text & Cache mechanics
│   ├── templates/xml_prompt_template.md # Standardized XML prompt layout template
│   └── experiments/wall_of_text_vs_xml.py # Profiler: XML delimiters & cache ordering
├── 03_rag_and_dynamic_context/        # Module 3: RAG & Dynamic Context
│   ├── README.md                      # 6-step RAG pipeline & Database formulation
│   └── src/                           # markdown_loader.py, grounded_rag_engine.py
├── 04_tool_calling_optimization/      # Module 4: Effective Tool Calling & Sandbox
│   ├── README.md                      # Triple tool penalty & shaping formulas
│   └── src/                           # deferred_loader.py, tool_result_shapers.py
├── 05_model_context_protocol_mcp/     # Module 5: Model Context Protocol (MCP)
│   ├── README.md                      # Warehouse dump problem & Watchman architecture
│   └── src/mcp_host_filtering_layer.py# MCP Watchman filtering host
├── 06_memory_management_systems/      # Module 6: Memory Architecture (Knit Problem 05)
│   ├── README.md                      # 3 memory taxonomies & deduplication rules
│   └── src/mem0_engineering_layer.py  # Custom Mem0 wrapper & XML injector
├── 07_context_compression/            # Module 7: Context Compression (Knit Problem 05)
│   ├── README.md                      # Dual-layer compression architecture
│   └── src/                           # lossless_cleaner.py, threshold_compactor.py
└── core/                              # 5 Master Core Execution Pipelines
    ├── prompt_and_rag.py              # Knowledge Engine (RAG & Cache Order)
    ├── tool_optimization.py           # Context Optimization Engine
    ├── programmatic_sandbox.py        # Python Execution Sandbox
    ├── mcp_watchman_host.py           # MCP Watchman Host Gateway
    └── memory_and_compression.py      # Memory & Compression Engine
```

---

## 📊 Comprehensive Benchmark Summary

All metrics were benchmarked using local inference profiling and context token tracking (`prompt_eval_count`):

| Optimization Strategy | Module / Target | Baseline Metric | Engineered Metric | Measured Performance Gain |
| :--- | :--- | :--- | :--- | :--- |
| **KV Cache Prefix Protection** | Module 2 | Dynamic top: 4 chars matched (1.6% reuse) | Static top: 125 chars matched (49.6% reuse) | **31x Improvement in Cache Reuse** |
| **Tool Definitions Overhead** | Module 4 / `core` | 6 raw tools schema: 175 tokens | Deferred (`search_tools` only): 39 tokens | **77.7% Baseline Overhead Reduction** |
| **Tool Payload Field Pruning** | Module 4 / `core` | Raw weather API payload: 163 tokens | Pruned output: 7 tokens | **95.7% Token Reduction** |
| **Tabular Array JSON -> CSV** | Module 4 / `core` | Array of objects: 31 tokens | Formatted CSV string: 5 tokens | **83.9% Token Reduction** |
| **Programmatic Tool Execution** | Module 4 / `core` | 100-record query: >15,000 tokens | Sandbox output: 2 lines (~15 tokens) | **>99.9% Context Savings** |
| **MCP Watchman Host Filtering** | Module 5 / `core` | Naive warehouse dump: ~7,367 tokens | Watchman host context: ~72 tokens | **99.0% Context Footprint Reduction** |
| **Lossless Regex Cleaning** | Module 7 / `core` | Raw output with ANSI/borders: 286 chars | Cleaned output text: 103 chars | **63.99% Noise Reduction** |

---

## 🧠 Core Module Breakdown

### 1. Module 1: Foundations (`01_foundations/`)
* **Core Concepts**: The 7 Components of Context, Signal-to-Noise Ratio, and foundational analogies (*World-Class Kitchen*, *Stateless Ghajini*, *Intern Onboarding*).
* **Demo**: `01_foundations/demos/portfolio_agent.py` tracks multi-turn token accumulation.

### 2. Module 2: Prompt Structuring & KV Caching (`02_prompt_structure_and_kv_cache/`)
* **Core Concepts**: Eliminates the 5 failure modes of the Wall of Text.
* **Architecture**: Enforces explicit XML containers (`<system_instruction>`, `<user_memory>`, `<retrieved_documentation>`, `<user_question>`).
* **KV Cache Rule**: Places static elements at the top and dynamic queries at the bottom.

### 3. Module 3: Knowledge Engine & Strict RAG (`03_rag_and_dynamic_context/` & `core/prompt_and_rag.py`)
* **Core Concepts**: Structure-preserving Markdown loading and Contextual Retrieval.
* **Grounding Engine**: Enforces strict cosine vector similarity threshold (`KNOWLEDGE_THRESHOLD = 0.45`). Forces explicit refusal when no chunks match.

### 4. Module 4: Effective Tool Calling (`04_tool_calling_optimization/` & `core/tool_optimization.py`, `core/programmatic_sandbox.py`)
* **Core Concepts**: Solves the Triple Tool Penalty via Deferred Loading, Result Shaping (JSON to CSV), and Programmatic Sandbox Execution.

### 5. Module 5: MCP Watchman Host (`05_model_context_protocol_mcp/` & `core/mcp_watchman_host.py`)
* **Core Concepts**: Intercepts naive Model Context Protocol (MCP) server dumps using deferred tool loading, RAG resource filtering, and un-loaded tool execution guards.

### 6. Modules 6 & 7: Memory & Compression Engine (`06_memory_management_systems/`, `07_context_compression/` & `core/memory_and_compression.py`)
* **Memory Taxonomies**: Semantic, Procedural, and Episodic memory stores with conflict deduplication.
* **Dual Compression Engine**: Layer 1 Lossless Regex Cleaning + Layer 2 Lossy Compaction.
* **Golden Rule**: Memory extraction strictly operates on raw uncompressed messages in parallel with summarization.

---

## 🎯 Mapping to Knit Internship Problem 05

This repository directly solves every core challenge outlined in **Knit Internship Problem 05 ("Memory, Context and Knowledge")**:

* **Context Windows & Token Limits**: Modules 2 & 7 (KV Cache, Lossless Regex Cleaning).
* **Short-Term vs. Long-Term Memory**: Module 6 (Short-term thread buffer vs. Mem0 Multi-Tier LTM).
* **RAG & Vector Search**: Module 3 (Markdown Chunking & Threshold RAG >= 0.45).
* **Summarising, Updating, Expiring Info**: Modules 6 & 7 (Dual Compaction & State Deduplication).
* **Telling When It Does Not Know**: Module 3 (Ignorance Clause & NO_RELEVANT_CONTEXT_FOUND).

---

## ⚡ Quickstart & Verification

To execute and verify all five core pipelines:

```bash
python core/prompt_and_rag.py
python core/tool_optimization.py
python core/programmatic_sandbox.py
python core/mcp_watchman_host.py
python core/memory_and_compression.py
```

---

## 📜 License
MIT License.
