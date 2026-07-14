"""FastAPI application entry point.

Run it with:  uvicorn app.main:app --reload   (from the backend/ folder)
or:           python run.py
Interactive API docs are then at http://localhost:8000/docs — handy both for
debugging and for wiring PaperTrail into your JARVIS project later.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .config import get_settings
from .db import init_db
from .routers import chat, papers

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="PaperTrail API", version=__version__, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["meta"])
def health():
    return {
        "status": "ok",
        "version": __version__,
        "data_dir": str(settings.data_dir),
        "llm_model": settings.llm_model,
        "embed_model": settings.embed_model,
    }


app.include_router(papers.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
