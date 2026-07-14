"""RAG orchestration: embed the question, retrieve, guard, generate, cite.

The flow, and where hallucinations are stopped at each step:
  1. Embed the question.
  2. Retrieve top-k chunks from Chroma.
  3. GUARD: drop chunks whose distance exceeds MAX_DISTANCE. If none survive,
     refuse immediately without ever calling the LLM.
  4. Generate an answer constrained to those chunks (see llm_service).
  5. Parse [n] markers out of the answer and map them back to real page/bbox
     citations. An answer with no valid markers is reported as not grounded.
"""

import json
import re
from typing import List, Optional

from ..config import get_settings
from . import embedding_service, llm_service, vector_service

_MARKER_RE = re.compile(r"\[(\d+)\]")


def _to_citation(marker: int, passage: dict) -> dict:
    meta = passage["meta"]
    bbox = json.loads(meta["bbox"]) if meta.get("bbox") else None
    text = passage["text"]
    snippet = text[:240] + ("…" if len(text) > 240 else "")
    return {
        "marker": marker,
        "paper_id": meta["paper_id"],
        "paper_title": meta["paper_title"],
        "page": int(meta["page"]),
        "bbox": bbox,
        "snippet": snippet,
        "distance": round(passage["distance"], 4),
    }


def ask(question: str, paper_id: Optional[str] = None) -> dict:
    settings = get_settings()

    question = (question or "").strip()
    if not question:
        return {"answer": llm_service.REFUSAL, "grounded": False, "citations": [], "sources": []}

    query_vec = embedding_service.embed_texts([question], kind="query")[0]
    passages = vector_service.query(query_vec, top_k=settings.top_k, paper_id=paper_id)

    # Anti-hallucination guard: keep only sufficiently-close passages.
    passages = [p for p in passages if p["distance"] <= settings.max_distance]
    if not passages:
        return {"answer": llm_service.REFUSAL, "grounded": False, "citations": [], "sources": []}

    sources = [_to_citation(i + 1, p) for i, p in enumerate(passages)]

    answer_text = llm_service.answer(question, passages)

    used_markers = sorted({int(n) for n in _MARKER_RE.findall(answer_text)})
    citations: List[dict] = [
        _to_citation(n, passages[n - 1]) for n in used_markers if 1 <= n <= len(passages)
    ]

    grounded = answer_text.strip() != llm_service.REFUSAL and len(citations) > 0
    return {
        "answer": answer_text,
        "grounded": grounded,
        "citations": citations,
        "sources": sources,
    }
