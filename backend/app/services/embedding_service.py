"""Embeddings via your local Ollama server (nomic-embed-text).

nomic-embed-text is trained with task prefixes: passages you want to *find* are
embedded with 'search_document:' and the user's query with 'search_query:'.
Using the right prefix on each side measurably improves retrieval quality, so
we do it here rather than embedding raw text.
"""

from typing import List

import httpx

from ..config import get_settings


def _embed_one(client: httpx.Client, model: str, base_url: str, text: str) -> List[float]:
    resp = client.post(
        f"{base_url}/api/embeddings",
        json={"model": model, "prompt": text},
    )
    resp.raise_for_status()
    return resp.json()["embedding"]


def embed_texts(texts: List[str], kind: str) -> List[List[float]]:
    """Embed a list of texts. `kind` is 'document' or 'query'."""
    settings = get_settings()
    prefix = "search_document: " if kind == "document" else "search_query: "
    vectors: List[List[float]] = []
    with httpx.Client(timeout=120.0) as client:
        for text in texts:
            vectors.append(
                _embed_one(
                    client, settings.embed_model, settings.ollama_base_url, prefix + text
                )
            )
    return vectors
