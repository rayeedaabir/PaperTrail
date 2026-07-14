"""Paper endpoints: upload (+ index), list, serve the raw PDF, delete."""

import shutil
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import Paper
from ..schemas import PaperOut
from ..services import chunk_service, embedding_service, pdf_service, vector_service

router = APIRouter(prefix="/papers", tags=["papers"])


def _process_paper(paper: Paper, db: Session) -> None:
    """Extract -> chunk -> embed -> store. Runs inline; sets status ready/error."""
    settings = get_settings()
    try:
        doc = pdf_service.extract_document(paper.stored_path)
        if pdf_service.total_words(doc["pages"]) == 0:
            paper.status = "error"
            paper.error = (
                "No selectable text found. This looks like a scanned PDF; "
                "OCR support is on the roadmap."
            )
            db.commit()
            return

        chunks = chunk_service.build_chunks(
            doc["pages"], settings.chunk_words, settings.chunk_overlap
        )
        title = doc["title"] or paper.filename
        embeddings = embedding_service.embed_texts(
            [c["text"] for c in chunks], kind="document"
        )
        vector_service.add_chunks(paper.id, title, chunks, embeddings)

        paper.title = title
        paper.num_pages = doc["num_pages"]
        paper.num_chunks = len(chunks)
        paper.status = "ready"
        paper.error = ""
        db.commit()
    except Exception as exc:  # noqa: BLE001 - surface any failure to the UI
        paper.status = "error"
        paper.error = str(exc)[:500]
        db.commit()


@router.post("", response_model=PaperOut)
def upload_paper(file: UploadFile = File(...), db: Session = Depends(get_db)):
    settings = get_settings()
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are accepted.")

    paper = Paper(filename=file.filename, title=file.filename, stored_path="")
    db.add(paper)
    db.flush()  # assigns paper.id so we can name the file after it

    dest = settings.papers_dir / f"{paper.id}.pdf"
    with open(dest, "wb") as out:
        shutil.copyfileobj(file.file, out)

    if not pdf_service.is_pdf(str(dest)):
        dest.unlink(missing_ok=True)
        db.rollback()
        raise HTTPException(status_code=400, detail="That file is not a valid PDF.")

    paper.stored_path = str(dest)
    db.commit()
    db.refresh(paper)

    _process_paper(paper, db)
    db.refresh(paper)
    return paper.to_dict()


@router.get("", response_model=List[PaperOut])
def list_papers(db: Session = Depends(get_db)):
    papers = db.query(Paper).order_by(Paper.created_at.desc()).all()
    return [p.to_dict() for p in papers]


@router.get("/{paper_id}/file")
def get_pdf(paper_id: str, db: Session = Depends(get_db)):
    paper = db.get(Paper, paper_id)
    if not paper or not Path(paper.stored_path).exists():
        raise HTTPException(status_code=404, detail="PDF not found.")
    return FileResponse(
        paper.stored_path, media_type="application/pdf", filename=paper.filename
    )


@router.delete("/{paper_id}")
def delete_paper(paper_id: str, db: Session = Depends(get_db)):
    paper = db.get(Paper, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found.")

    vector_service.delete_paper(paper_id)
    stored = Path(paper.stored_path)
    if stored.exists():
        stored.unlink(missing_ok=True)

    db.delete(paper)
    db.commit()
    return {"ok": True, "id": paper_id}
