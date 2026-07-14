"""Chat endpoint: ask a grounded question over the library (or one paper)."""

from fastapi import APIRouter

from ..schemas import ChatRequest, ChatResponse
from ..services import rag_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest):
    return rag_service.ask(req.question, paper_id=req.paper_id)
