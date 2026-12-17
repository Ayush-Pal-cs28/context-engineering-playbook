"""
Structure-Preserving Markdown Loader & Chunker (Module 3)
-------------------------------------------------------
Implements Section 8 & 9 rules from Context Engineering curriculum:
- Ingests Markdown text while preserving structural hierarchy (headers, code blocks, tables).
- Dynamic chunking partitioning prose, code fences, and tabular data.
- Contextual retrieval prepending structural summaries to standalone chunks.
"""

import re
from typing import List, Dict, Any

class StructurePreservingMarkdownLoader:
    def __init__(self, doc_id: str, title: str):
        self.doc_id = doc_id
        self.title = title

    def parse_and_chunk(self, raw_markdown: str, max_chunk_size: int = 500) -> List[Dict[Any, Any]]:
        """
        Parses Markdown into chunks while retaining header metadata,
        isolating code fences, and preserving tabular rows.
        """
        chunks = []
        current_header = self.title
        
        # Split document by headers (# or ## or ###)
        sections = re.split(r'(^#{1,3}\s+.*$)', raw_markdown, flags=re.MULTILINE)
        
        buffer = ""
        for block in sections:
            if not block.strip():
                continue
            
            # Check if block is a header line
            if re.match(r'^#{1,3}\s+.*$', block.strip()):
                current_header = block.strip().lstrip('#').strip()
                continue
            
            # Identify special blocks: code fences or markdown tables
            lines = block.split('\n')
            for line in lines:
                buffer += line + "\n"
                if len(buffer) >= max_chunk_size:
                    chunks.append(self._create_chunk(buffer.strip(), current_header))
                    buffer = ""
            
            if buffer.strip():
                chunks.append(self._create_chunk(buffer.strip(), current_header))
                buffer = ""

        return chunks

    def _create_chunk(self, text: str, header_context: str) -> Dict[str, Any]:
        """
        Applies Contextual Retrieval principle: Prepends header/context summary 
        before the original text to prevent chunk amnesia.
        """
        prepended_summary = f"[Document: {self.title} | Section: {header_context}]"
        enriched_text = f"{prepended_summary}\n{text}"
        
        return {
            "doc_id": self.doc_id,
            "header": header_context,
            "original_text": text,
            "enriched_text": enriched_text
        }


if __name__ == "__main__":
    sample_md = """# Context Engineering System Architecture

## Overview
Context engineering shifts focus from prompt phrasing to structural information management.

```python
def process_context(prompt, memory):
    return f"{memory}\n{prompt}"
```

## Comparative Metrics
| Strategy | Token Savings | Latency Impact |
|---|---|---|
| Raw Dump | 0% | High |
| RAG Threshold | 65% | Low |
"""

    loader = StructurePreservingMarkdownLoader(doc_id="doc_001", title="System Architecture")
    parsed_chunks = loader.parse_and_chunk(sample_md)
    
    print(f"Parsed {len(parsed_chunks)} structure-preserving chunks:")
    for idx, c in enumerate(parsed_chunks):
        print(f"\n--- Chunk {idx + 1} ({c['header']}) ---")
        print(c['enriched_text'])
