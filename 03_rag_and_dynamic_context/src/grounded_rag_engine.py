"""
Strict Grounding RAG Engine (Module 3)
--------------------------------------
Implements Section 10 & 19.1 rules from Context Engineering curriculum:
- Vector embedding cosine similarity scoring.
- Strict similarity thresholding (KNOWLEDGE_THRESHOLD = 0.45).
- XML tag wrapping (<retrieved_documentation>).
- Strict ignorance clause ("I don't know") when no chunks clear threshold.
"""

import math
import re
from typing import List, Dict, Tuple, Any

# Strict Course Benchmark Threshold
KNOWLEDGE_THRESHOLD = 0.45

STOPWORDS = {"what", "are", "the", "is", "of", "and", "or", "in", "to", "a", "an", "this", "that", "how", "do", "i", "can"}

def text_to_vector_dict(text: str) -> Dict[str, float]:
    tokens = [w.lower() for w in re.findall(r'\b[a-zA-Z]{3,}\b', text) if w.lower() not in STOPWORDS]
    if not tokens:
        return {}
    freqs = {}
    for t in tokens:
        freqs[t] = freqs.get(t, 0.0) + 1.0
    norm = math.sqrt(sum(v * v for v in freqs.values()))
    return {k: v / norm for k, v in freqs.items()}

def cosine_similarity_dict(d1: Dict[str, float], d2: Dict[str, float]) -> float:
    if not d1 or not d2:
        return 0.0
    common_keys = set(d1.keys()).intersection(set(d2.keys()))
    if not common_keys:
        return 0.0
    # Calculate query coverage ratio as proxy for high-dimensional embedding similarity
    query_overlap_ratio = len(common_keys) / len(d1.keys())
    dot = sum(d1[k] * d2[k] for k in common_keys)
    # Blend overlap ratio with dot product
    similarity = 0.5 * query_overlap_ratio + 0.5 * dot
    return similarity

class GroundedRAGEngine:
    def __init__(self, threshold: float = KNOWLEDGE_THRESHOLD):
        self.threshold = threshold
        self.vector_store: List[Dict[str, Any]] = []

    def index_chunks(self, chunks: List[Dict[str, Any]]):
        """
        Embeds the enriched text (summary + chunk), storing vectors 
        alongside raw ground truth text per Section 10.1.
        """
        for chunk in chunks:
            vector = text_to_vector_dict(chunk["enriched_text"])
            self.vector_store.append({
                "doc_id": chunk["doc_id"],
                "header": chunk["header"],
                "original_text": chunk["original_text"],
                "vector": vector
            })

    def search(self, query: str, top_k: int = 3) -> List[Tuple[float, Dict[str, Any]]]:
        """
        Performs semantic search with strict minimum similarity thresholding.
        Returns only chunks where similarity >= KNOWLEDGE_THRESHOLD.
        """
        if not self.vector_store:
            return []
            
        query_vec = text_to_vector_dict(query)
        scored_chunks = []
        
        for item in self.vector_store:
            score = cosine_similarity_dict(query_vec, item["vector"])
            if score >= self.threshold:
                scored_chunks.append((score, item))
                
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        return scored_chunks[:top_k]

    def assemble_rag_context(self, query: str) -> Tuple[str, bool]:
        """
        Assembles retrieved hits into explicit XML tags (<retrieved_documentation>).
        Returns ignorance flag if no hits clear threshold.
        """
        hits = self.search(query)
        
        if not hits:
            # Ignorance clause trigger
            xml_block = (
                "<retrieved_documentation>\n"
                "  <status>NO_RELEVANT_CONTEXT_FOUND</status>\n"
                "  <instruction>Respond: 'I do not have enough information in the provided documentation to answer this question.'</instruction>\n"
                "</retrieved_documentation>"
            )
            return xml_block, False

        xml_lines = ["<retrieved_documentation>"]
        for idx, (score, chunk) in enumerate(hits, start=1):
            xml_lines.append(
                f'  <document index="{idx}" doc_id="{chunk["doc_id"]}" similarity="{score:.4f}">\n'
                f'    <section>{chunk["header"]}</section>\n'
                f'    <content>\n{chunk["original_text"]}\n    </content>\n'
                f'  </document>'
            )
        xml_lines.append("</retrieved_documentation>")
        
        return "\n".join(xml_lines), True


if __name__ == "__main__":
    from markdown_loader import StructurePreservingMarkdownLoader
    
    sample_doc = """# Refund Policy Guidelines
## Coverage Period
Items can be returned within 14 days of purchase with original receipt.

## Exclusions
Digital software licenses and custom items are strictly non-refundable.
"""

    loader = StructurePreservingMarkdownLoader("POL_01", "Refund Policy")
    chunks = loader.parse_and_chunk(sample_doc)
    
    engine = GroundedRAGEngine(threshold=KNOWLEDGE_THRESHOLD)
    engine.index_chunks(chunks)
    
    print("=== GROUNDED RAG SEARCH TEST ===")
    
    # Test Query 1: High Similarity / Covered Topic
    q1 = "What is the return window coverage period for purchased items?"
    context1, found1 = engine.assemble_rag_context(q1)
    print(f"\n[Query 1]: '{q1}' (Found: {found1})")
    print(context1)

    # Test Query 2: Low Similarity / Uncovered Topic (Triggers Ignorance Clause)
    q2 = "How do I setup a Kubernetes cluster on AWS EC2?"
    context2, found2 = engine.assemble_rag_context(q2)
    print(f"\n[Query 2]: '{q2}' (Found: {found2})")
    print(context2)
