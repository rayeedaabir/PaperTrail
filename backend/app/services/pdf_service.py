"""PDF text extraction with per-word coordinates, powered by PyMuPDF (fitz).

Why PyMuPDF instead of pdfplumber (the original README's choice)? Because it
returns the bounding box of every word. Those coordinates are what let the
frontend jump to and highlight the *exact* passage a citation came from — the
NotebookLM-style feature. Without coordinates we could only say "page 4".
"""

from typing import List

import fitz  # PyMuPDF


def is_pdf(path: str) -> bool:
    """Cheap magic-byte check: real PDFs start with '%PDF'."""
    try:
        with open(path, "rb") as fh:
            return fh.read(5).startswith(b"%PDF")
    except OSError:
        return False


def _guess_title(doc: "fitz.Document", pages: List[dict]) -> str:
    """Best-effort title: PDF metadata first, else the first line of page 1."""
    meta_title = (doc.metadata or {}).get("title", "") or ""
    meta_title = meta_title.strip()
    if len(meta_title) >= 4 and "untitled" not in meta_title.lower():
        return meta_title[:300]
    if pages and pages[0]["words"]:
        # Reconstruct the first text line from the top of page 1.
        first_page = doc[0]
        text = (first_page.get_text("text") or "").strip()
        for line in text.splitlines():
            line = line.strip()
            if len(line) >= 4:
                return line[:300]
    return ""


def extract_document(path: str) -> dict:
    """Open a PDF and return its pages with word-level coordinates.

    Returns:
        {
          "num_pages": int,
          "title": str,
          "pages": [
            {"page": 1, "width": float, "height": float,
             "words": [{"text": str, "bbox": [x0, y0, x1, y1]}, ...]},
            ...
          ],
        }
    Coordinates are in PDF points with a top-left origin (fitz's default),
    which lines up with how react-pdf renders in the browser.
    """
    doc = fitz.open(path)
    pages: List[dict] = []
    for index in range(doc.page_count):
        page = doc[index]
        rect = page.rect
        # get_text("words") -> tuples: (x0, y0, x1, y1, word, block, line, word_no)
        words = page.get_text("words")
        word_list = [
            {"text": w[4], "bbox": [float(w[0]), float(w[1]), float(w[2]), float(w[3])]}
            for w in words
            if w[4].strip()
        ]
        pages.append(
            {
                "page": index + 1,
                "width": float(rect.width),
                "height": float(rect.height),
                "words": word_list,
            }
        )

    title = _guess_title(doc, pages)
    num_pages = doc.page_count
    doc.close()
    return {"num_pages": num_pages, "title": title, "pages": pages}


def total_words(pages: List[dict]) -> int:
    return sum(len(p["words"]) for p in pages)
