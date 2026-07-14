"""Pydantic request/response models — the API contract the frontend relies on."""

from typing import List, Optional

from pydantic import BaseModel


class PaperOut(BaseModel):
    id: str
    filename: str
    title: str
    num_pages: int
    num_chunks: int
    status: str
    error: str = ""
    created_at: Optional[str] = None


class Citation(BaseModel):
    marker: int                      # the [n] number as it appears in the answer
    paper_id: str
    paper_title: str
    page: int                        # 1-based page number in the source PDF
    bbox: Optional[List[float]] = None  # [x0, y0, x1, y1] in PDF points, top-left origin
    snippet: str                     # the retrieved passage text (trimmed)
    distance: float                  # cosine distance; lower = more relevant


class ChatRequest(BaseModel):
    question: str
    paper_id: Optional[str] = None   # scope to one paper, or None for the whole library


class ChatResponse(BaseModel):
    answer: str
    grounded: bool                   # True when the answer is backed by cited passages
    citations: List[Citation]        # passages the model actually cited
    sources: List[Citation]          # every passage retrieved (for verification)
