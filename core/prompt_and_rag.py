"""
Knowledge Engine: Prompt Structuring & Strict RAG (core/prompt_and_rag.py)
-------------------------------------------------------------------------
Combines Module 2 & 3 Course Implementations:
1. Standardized XML Delimiters (<system_instruction>, <retrieved_documentation>, <user_question>)
2. KV Cache-Friendly Ordering (Static System Instruction Top, Dynamic RAG Bottom)
3. Structure-Preserving Markdown Ingestion
4. Strict Similarity Thresholding (KNOWLEDGE_THRESHOLD = 0.45)
5. Strict Ignorance Clause ("I don't know")
"""

import sys
import os

# Add Module 3 src to python path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../03_rag_and_dynamic_context/src")))

from markdown_loader import StructurePreservingMarkdownLoader
from grounded_rag_engine import GroundedRAGEngine, KNOWLEDGE_THRESHOLD

SYSTEM_INSTRUCTION = """<system_instruction>
You are a strict, grounded AI assistant.
Follow these rules unconditionally:
1. Answer questions ONLY using the facts provided inside the <retrieved_documentation> section.
2. If <retrieved_documentation> indicates NO_RELEVANT_CONTEXT_FOUND or if the answer is not fully supported by the document content, respond exactly: "I do not have enough information in the provided documentation to answer this question."
3. Never make assumptions, use external pre-training facts, or extrapolate beyond the provided text.
</system_instruction>"""

class KnowledgeEnginePipeline:
    def __init__(self, doc_id: str, doc_title: str, raw_markdown: str):
        self.doc_id = doc_id
        self.doc_title = doc_title
        
        # Step 1: Parse & Chunk via Structure-Preserving Loader
        loader = StructurePreservingMarkdownLoader(doc_id=doc_id, title=doc_title)
        self.chunks = loader.parse_and_chunk(raw_markdown)
        
        # Step 2: Index Chunks in Vector Search Engine
        self.rag_engine = GroundedRAGEngine(threshold=KNOWLEDGE_THRESHOLD)
        self.rag_engine.index_chunks(self.chunks)

    def assemble_prompt(self, user_query: str) -> str:
        """
        Assembles prompt in strict KV cache-friendly order:
        [1] Static System Instruction (Top)
        [2] Dynamic Retrieved RAG Block (Middle)
        [3] Dynamic User Question (Bottom)
        """
        rag_xml, found = self.rag_engine.assemble_rag_context(user_query)
        
        user_question_xml = f"<user_question>\n{user_query}\n</user_question>"
        
        full_prompt = f"{SYSTEM_INSTRUCTION}\n\n{rag_xml}\n\n{user_question_xml}"
        return full_prompt, found


if __name__ == "__main__":
    sample_corpus = """# Context Engineering Operational Specs

## Memory Taxonomies
Semantic memory stores durable facts about the user. Episodic memory logs time-stamped events.
Procedural memory holds operational rules and constraints.

## Token Threshold Compaction
When context size crosses the compaction threshold (e.g. 4000 tokens), old conversation turns are summarized while preserving active system facts.
"""

    pipeline = KnowledgeEnginePipeline(doc_id="CE_SPEC_01", doc_title="CE Operational Specs", raw_markdown=sample_corpus)
    
    print("=== CORE PROMPT & RAG ENGINE PIPELINE DEMO ===")
    
    # Test 1: Grounded Hit
    q1 = "What are the three types of memory taxonomies?"
    prompt1, hit1 = pipeline.assemble_prompt(q1)
    print(f"\n--- Test Query 1: '{q1}' (Hit: {hit1}) ---")
    print(prompt1)
    
    # Test 2: Ignorance Trigger
    q2 = "What is the capital city of France?"
    prompt2, hit2 = pipeline.assemble_prompt(q2)
    print(f"\n--- Test Query 2: '{q2}' (Hit: {hit2}) ---")
    print(prompt2)
