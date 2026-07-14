"""The grounded generation step: llama3 via Ollama, tightly constrained.

The whole anti-hallucination strategy lives in two places: the retrieval guard
in rag_service, and the SYSTEM_PROMPT below. The prompt forbids outside
knowledge, demands [n] citation markers, and specifies an exact refusal string
for when the passages don't contain the answer.
"""

from typing import List

import httpx

from ..config import get_settings

REFUSAL = "I couldn't find this in the uploaded papers."

SYSTEM_PROMPT = f"""You are PaperTrail, a research assistant that answers strictly from the user's uploaded papers.

Rules:
1. Use ONLY the numbered context passages provided in the user's message. Do not use any outside or prior knowledge.
2. Support every factual claim with a citation marker like [1] or [2] that refers to the passage you used. Put the marker immediately after the sentence it supports.
3. If the passages do not contain enough information to answer, reply with exactly this and nothing else: {REFUSAL}
4. Never invent citations, page numbers, authors, dates, numbers, or quotations. If it is not in the passages, do not state it.
5. Be concise and precise. Prefer the paper's own wording for definitions and reported results.
"""


def _build_context(passages: List[dict]) -> str:
    blocks = []
    for i, passage in enumerate(passages, start=1):
        meta = passage["meta"]
        header = f'[{i}] (from "{meta["paper_title"]}", page {meta["page"]})'
        blocks.append(f"{header}\n{passage['text']}")
    return "\n\n".join(blocks)


def answer(question: str, passages: List[dict]) -> str:
    """Send the grounded prompt to Ollama and return the raw answer text."""
    settings = get_settings()
    context = _build_context(passages)
    user_message = (
        f"Context passages:\n\n{context}\n\n"
        f"Question: {question}\n\n"
        "Answer using ONLY the passages above, with [n] citation markers."
    )

    payload = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
        "options": {"temperature": settings.llm_temperature},
    }

    with httpx.Client(timeout=300.0) as client:
        resp = client.post(f"{settings.ollama_base_url}/api/chat", json=payload)
        resp.raise_for_status()
        data = resp.json()

    return (data.get("message") or {}).get("content", "").strip()
