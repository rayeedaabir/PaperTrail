"""Chroma vector store wrapper.

One persistent collection ("papers") holds every chunk from every PDF. Each
entry carries the metadata a citation needs: which paper, which page, and the
bounding box on that page. Cosine distance is used for similarity.
"""

import json
from typing import List, Optional

import chromadb

from ..config import get_settings

_collection = None


def _get_collection():
    global _collection
    if _collection is None:
        settings = get_settings()
        client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        _collection = client.get_or_create_collection(
            name="papers", metadata={"hnsw:space": "cosine"}
        )
    return _collection


def add_chunks(
    paper_id: str, paper_title: str, chunks: List[dict], embeddings: List[List[float]]
) -> None:
    if not chunks:
        return
    collection = _get_collection()
    collection.add(
        ids=[f"{paper_id}:{i}" for i in range(len(chunks))],
        documents=[c["text"] for c in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "paper_id": paper_id,
                "paper_title": paper_title,
                "page": int(c["page"]),
                "bbox": json.dumps(c["bbox"]),  # Chroma metadata must be scalar
                "chunk_index": i,
            }
            for i, c in enumerate(chunks)
        ],
    )


def query(
    query_embedding: List[float], top_k: int, paper_id: Optional[str] = None
) -> List[dict]:
    """Return the top_k most similar chunks, optionally scoped to one paper."""
    collection = _get_collection()
    where = {"paper_id": paper_id} if paper_id else None
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    passages: List[dict] = []
    if result.get("ids") and result["ids"][0]:
        for doc, meta, dist in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        ):
            passages.append({"text": doc, "meta": meta, "distance": float(dist)})
    return passages


def delete_paper(paper_id: str) -> None:
    collection = _get_collection()
    collection.delete(where={"paper_id": paper_id})
