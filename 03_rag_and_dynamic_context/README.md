# Module 3: Retrieval-Augmented Generation (RAG) & Dynamic Context

## Overview & Core Theory
Retrieval-Augmented Generation (**RAG**) bridges the **Private Data Barrier** by dynamically injecting relevant external knowledge into the context window at query time. 

Without RAG, applications face two extremes:
1. **Memory Amnesia**: The LLM relies solely on static training weights and cannot answer questions about private or fast-changing data.
2. **Context Window Flooding**: Stuffed full documents into the context window trigger high latency, excessive costs, and severe "lost-in-the-middle" attention degradation.

RAG treats information as dynamic context: keeping the context window lean and populating it strictly with the specific chunks relevant to the immediate question.

---

## The 6-Step RAG Pipeline

```
[1. Document Collection] -> [2. Chunking] -> [3. Embedding]
                                                   |
[6. LLM Generation] <- [5. Query & Search] <- [4. Vector Store]
```

1. **Document Collection**: Ingesting raw scattered files (PDFs, docs, databases) into the workspace.
2. **Chunking**: Partitioning large documents into smaller, semantically coherent segments.
3. **Embedding**: Converting text chunks into high-dimensional numerical vectors (typically 768 to 4096 dimensions).
4. **Vector Storage**: Storing embeddings alongside ground-truth text and structural metadata.
5. **Query Embedding & Semantic Search**: Embedding the user query with the *exact same model* and retrieving nearest neighbors via distance metrics (e.g., cosine similarity).
6. **LLM Generation**: Passing retrieved chunks wrapped in structural tags to the LLM to generate a grounded, synthesized response.

---

## The Three Pillars of RAG

| Pillar | Components | Operational Role |
|---|---|---|
| **Database Formulation** | Document loading, chunking, embedding, vector storage | Builds the underlying knowledge base |
| **Retrieval** | Query embedding, semantic search, distance scoring | Surfaces relevant chunks per query |
| **LLM Usage** | Context assembly, strict XML wrapping, grounded generation | Synthesizes the final answer |

### Why Database Formulation Quality Caps Everything Downstream
* **Garbage In, Garbage Out**: A cluttered, un-structured database guarantees poor retrieval, regardless of search algorithm sophistication.
* **Retrieval Quality Is a Hard Ceiling**: If the correct chunk is missing from retrieval hits, prompt engineering cannot recover the answer.

---

## Golden Rules of RAG & Markdown Loading

1. **Always Load Documents in Markdown Format**: Markdown preserves header hierarchies (`#`, `##`), triple-backtick code fences, and tabular row-column associations natively aligned with LLM pre-training.
2. **Dynamic Chunking for Mixed Content**: Route prose to character splitters, code to syntax splitters, and tables to dedicated table splitters.
3. **Contextual Retrieval**: Prepend a short, chunk-specific context summary *before* the chunk text (never append) so standalone chunks retain semantic clarity during vector search.
4. **Exact Model Match**: Query embedding models must *exactly match* the database embedding model; otherwise, vector space alignment breaks.
5. **RAG with Similarity Threshold**: Replace raw Top-\(K\) retrieval with a strict similarity cutoff (`KNOWLEDGE_THRESHOLD = 0.45`). If no chunks clear the score, return nothing.
6. **Explicit Ignorance Clause**: Instruct the model to say "I don't know" when `<retrieved_documentation>` is empty or below threshold, eliminating hallucinations.
7. **Mentor's Rule — Don't Use RAG Everywhere**: If your dataset fits comfortably within the context window (e.g., 10k–20k tokens), direct context injection with KV caching is simpler, faster, and more accurate.
